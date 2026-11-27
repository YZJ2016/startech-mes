#!/usr/bin/env python3
"""上游私仓 PRO 应用与行业包六源变更雷达（只读，零外部依赖）。

用途：
  每轮拉取 `gitee/develop` 与 `kuaigeyun-aoci` 后，一键扫描受影响的上游私仓 PRO 应用与行业包信号，
  输出按应用分组的证据摘要（落入 `.tmp/pro-reverse/`，收口后清理），避免人工翻找遗漏。

扫描信号：
  1. `gitee/develop` 区间内的数据库迁移、后端单测、源码移出/删除（含 `.gitignore` 变更）
  2. `gitee/develop` 区间内新增/修改的 `zh-CN.ts` 键（按 `app.<code>.*` 归类）与 `platformUpdateLog.ts` 条目
  3. 开源主仓中新增/修改的 `optional_pro` / `import_pro_*` / `pro_app_available` / `require_pro_orm` 隐性契约调用点
  4. `kuaigeyun-aoci` 区间内新增/修改的 `.cursor/memory/features/*.md`、`.cursor/skills/` 与 `.cursor/rules/`

典型用法（在外层根仓执行）：
  python scripts/pro_reverse_radar.py --from 2488f0680d --to gitee/develop
  python scripts/pro_reverse_radar.py --from 2488f0680d --to gitee/develop --aoci-from HEAD~5 --aoci-to HEAD
  python scripts/pro_reverse_radar.py --from 2488f0680d --to gitee/develop --no-write
"""

from __future__ import annotations

import argparse
from collections import defaultdict
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MES_REPO = ROOT / "kuaigeyun-mes"
AOCI_REPO = ROOT / "kuaigeyun-aoci"
DIST_REPO = ROOT / "kuaigeyun-dist"
OUT_DIR = ROOT / ".tmp" / "pro-reverse"

# 9 PRO apps + 5 industry packages tracked locally
TRACKED_APPS: tuple[str, ...] = (
    "kuaiplm",
    "kuaioa",
    "kuaicaiwu",
    "kuaiiot",
    "kuaireport",
    "kuaiai",
    "kuaiconnect",
    "kuaivision",
    "kuaipd",
    "ind_electronics",
    "ind_relay",
    "ind_mold",
    "spoke_wheel",
    "ind_foreign_trade",
)

# Canonicalize hyphenated frontend/locale names to backend app codes
APP_ALIASES: dict[str, str] = {
    "ind-electronics": "ind_electronics",
    "ind-relay": "ind_relay",
    "ind-mold": "ind_mold",
    "spoke-wheel": "spoke_wheel",
    "ind-spoke-wheel": "spoke_wheel",
    "ind-foreign-trade": "ind_foreign_trade",
}

DEDICATED_KEYWORDS = ("haoligo", "haolisales", "funide_oa", "funide-oa", "haier_iot", "haierIot")

# Keyword patterns for classifying migrations, AOCI memories, update log entries
# Note: '_' is a word char in regex \b, so use (?<![a-z0-9]) / (?![a-z0-9]) to match snake_case & kebab-case tokens.
def _kw(*terms: str) -> re.Pattern[str]:
    return re.compile(r"(?<![a-z0-9])(" + "|".join(terms) + r")(?![a-z0-9])", re.IGNORECASE)


APP_KEYWORD_PATTERNS: dict[str, re.Pattern[str]] = {
    "kuaiplm": _kw(
        "kuaiplm", "plm", "rd_project", "rd_deliverable", "lab_request", "lab_board",
        "prototype_build", "project_proposal", "mold_sample", "bom_collab", "ecn", "trial_flow",
    ),
    "kuaioa": _kw(
        "kuaioa", "oa", "leave_request", "attendance", "payroll_settlement", "minimum_wage",
        "living_payout", "living_advance", "reward_record", "form_request", "hire_introducer", "employee_movement",
    ),
    "kuaicaiwu": _kw(
        "kuaicaiwu", "finance", "gl", "voucher", "coa", "accounting_period", "opening_balance",
        "fixed_asset", "fa_asset", "fa_category", "fa_change", "fa_depreciation", "tax_period",
        "purchase_invoice", "sales_invoice", "invoice_receipt_complete", "invoice_item_line",
        "receivable", "payable", "partner_statement", "fund_transfer", "other_expense",
        "inventory_cost", "price_settlement",
    ),
    "kuaiiot": _kw(
        "kuaiiot", "iot", "line_clear", "command_device_id", "mqtt_publisher",
        "edge_config", "sanyi_line", "oee_live",
    ),
    "kuaireport": _kw(
        "kuaireport", "dashboard_visual", "bigscreen", "share_access_log", "report_subscription", "full_trace",
    ),
    "kuaiai": _kw(
        "kuaiai", "kuai_ai", "faq_seed", "material_health", "capability_mode", "pulse_count", "rag_retrieval",
    ),
    "kuaiconnect": _kw(
        "kuaiconnect", "kingdee", "document_push", "inbound_sync", "avb_precheck",
        "sync_run_outcome", "inventory_aux_unit", "application_connection", "other_outbound_push",
    ),
    "kuaivision": _kw("kuaivision", "vision_inspection", "vision_recipe", "vision_camera"),
    "kuaipd": _kw("kuaipd", "delivery_project"),
    "ind_electronics": _kw("ind[_-]electronics", "esd", "packing_asn", "label_oem"),
    "ind_relay": _kw("ind[_-]relay", "line_product", "auto_clear", "relay_line"),
    "ind_mold": _kw("ind[_-]mold", "program_sheet", "material_arrival"),
    "spoke_wheel": _kw("spoke[_-]wheel", "ind[_-]spoke[_-]wheel", "concentricity"),
    "ind_foreign_trade": _kw("ind[_-]foreign[_-]trade", "export_customer", "market_scope"),
}

OPTIONAL_PRO_LINE_RE = re.compile(
    r"(optional_pro|import_pro_module|try_import_pro_module|import_pro_attr|pro_app_available|require_pro_orm|pro_orm_ready|from\s+apps\.("
    + "|".join(TRACKED_APPS)
    + r")\b)"
)

LOCALE_KEY_RE = re.compile(r"""^\+\s*['"]?(app\.([a-z0-9_-]+)\.[^'":\s]+)['"]?\s*:""")
UPDATE_LOG_ID_RE = re.compile(r"""^\+\s*id:\s*['"]([^'"]+)['"]""")


def run_git(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "-c", "core.quotepath=false", *args],
        cwd=repo,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=check,
    )


def resolve_short_sha(repo: Path, ref: str) -> str:
    r = run_git(repo, "rev-parse", "--short=10", ref, check=False)
    return r.stdout.strip() if r.returncode == 0 else ref


def canonical_app(raw: str) -> str | None:
    norm = raw.strip().lower()
    if norm in TRACKED_APPS:
        return norm
    return APP_ALIASES.get(norm)


def is_dedicated(text: str) -> bool:
    low = text.lower()
    return any(k.lower() in low for k in DEDICATED_KEYWORDS)


def classify_text(text: str) -> list[str]:
    if is_dedicated(text):
        return []
    hits: list[str] = []
    for app, rx in APP_KEYWORD_PATTERNS.items():
        if rx.search(text):
            hits.append(app)
    return hits


def scan_mes_range(rev_from: str, rev_to: str) -> dict[str, dict[str, list[str]]]:
    data: dict[str, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
    meta: dict[str, list[str]] = defaultdict(list)

    # 1. File-level name-status across range
    r_ns = run_git(MES_REPO, "diff", "--name-status", f"{rev_from}..{rev_to}", check=False)
    if r_ns.returncode != 0:
        raise RuntimeError(f"git diff failed on kuaigeyun-mes ({rev_from}..{rev_to}): {r_ns.stderr.strip()}")

    src_removed_counts: dict[str, int] = defaultdict(int)
    for line in r_ns.stdout.splitlines():
        if not line.strip():
            continue
        parts = line.split("\t")
        status = parts[0]
        path = parts[-1]

        if is_dedicated(path):
            meta["dedicated_skipped"].append(f"{status} `{path}`")
            continue

        # Source deletions (detect private-repo migration events like 63c99d66b0)
        m_src = re.match(r"^riveredge-(?:backend|frontend)/src/apps/([^/]+)/", path)
        if m_src and status.startswith("D"):
            app = canonical_app(m_src.group(1))
            if app:
                src_removed_counts[app] += 1
            elif m_src.group(1) == "kuaizhizao" and "/finance/" in path:
                src_removed_counts["kuaicaiwu"] += 1

        # Migrations
        if path.startswith("riveredge-backend/migrations/models/") and path.endswith(".py"):
            apps = classify_text(path)
            if not apps:
                data["_unclassified"]["migrations"].append(f"{status} `{path}`")
            else:
                for app in apps:
                    data[app]["migrations"].append(f"{status} `{path}`")

        # Tests under tests/apps/<app>/
        m_test = re.match(r"^riveredge-backend/tests/apps/([^/]+)/(.+)$", path)
        if m_test:
            app = canonical_app(m_test.group(1))
            if app:
                data[app]["tests"].append(f"{status} `{path}`")
            elif m_test.group(1) == "kuaizhizao" and "finance" in m_test.group(2).lower():
                data["kuaicaiwu"]["tests"].append(f"{status} `{path}`")

    for app, cnt in sorted(src_removed_counts.items()):
        data[app]["source_moved_or_deleted"].append(f"开源主仓删除了 `{cnt}` 个源码文件（疑似迁出至上游私仓）")

    # 2. zh-CN.ts added/changed app.<code>.* keys
    zh_path = "riveredge-frontend/src/locales/zh-CN.ts"
    r_zh = run_git(MES_REPO, "diff", "-U0", f"{rev_from}..{rev_to}", "--", zh_path, check=False)
    for line in r_zh.stdout.splitlines():
        if line.startswith("+++"):
            continue
        m = LOCALE_KEY_RE.match(line)
        if not m:
            continue
        full_key, app_raw = m.group(1), m.group(2)
        if is_dedicated(full_key):
            continue
        app = canonical_app(app_raw)
        if app:
            data[app]["locale_keys"].append(full_key)
        elif app_raw == "kuaizhizao" and any(
            k in full_key.lower() for k in ("finance", "invoice", "receivable", "payable", "statement", "expense")
        ):
            data["kuaicaiwu"]["locale_keys"].append(full_key)

    # 3. platformUpdateLog.ts added entry ids
    log_path = "riveredge-frontend/src/pages/system/dashboard/platformUpdateLog.ts"
    r_log = run_git(MES_REPO, "diff", "-U0", f"{rev_from}..{rev_to}", "--", log_path, check=False)
    for line in r_log.stdout.splitlines():
        m = UPDATE_LOG_ID_RE.match(line)
        if not m:
            continue
        entry_id = m.group(1)
        apps = classify_text(entry_id)
        for app in apps:
            data[app]["update_log_ids"].append(entry_id)

    # 4. optional_pro / cross-app hook changes in backend src
    r_hooks = run_git(
        MES_REPO,
        "diff",
        "-U0",
        f"{rev_from}..{rev_to}",
        "--",
        "riveredge-backend/src/",
        check=False,
    )
    current_file = ""
    seen_hooks: set[tuple[str, str]] = set()
    for line in r_hooks.stdout.splitlines():
        if line.startswith("+++ b/"):
            current_file = line[6:]
            continue
        if not line.startswith("+") or line.startswith("+++"):
            continue
        if not current_file or is_dedicated(current_file):
            continue
        if not OPTIONAL_PRO_LINE_RE.search(line):
            continue
        # Ignore deletions/self-imports inside the target app itself
        apps = classify_text(line)
        for app in apps:
            if f"/apps/{app}/" in current_file:
                continue
            snippet = line[1:].strip()
            key = (app, f"{current_file}: {snippet}")
            if key not in seen_hooks:
                seen_hooks.add(key)
                data[app]["optional_pro_hooks"].append(f"`{current_file}` → `{snippet[:120]}`")

    # 5. .gitignore additions referencing tracked apps
    r_gi = run_git(MES_REPO, "diff", "-U0", f"{rev_from}..{rev_to}", "--", ".gitignore", check=False)
    for line in r_gi.stdout.splitlines():
        if not line.startswith("+") or line.startswith("+++"):
            continue
        val = line[1:].strip()
        if not val or val.startswith("#"):
            continue
        apps = classify_text(val)
        for app in apps:
            data[app]["gitignore_rules"].append(f"`{val}`")

    if meta["dedicated_skipped"]:
        data["_meta"]["dedicated_skipped_count"].append(str(len(meta["dedicated_skipped"])))
    return data


def scan_aoci_range(aoci_from: str | None, aoci_to: str) -> dict[str, dict[str, list[str]]]:
    data: dict[str, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
    if not AOCI_REPO.is_dir():
        return data

    if not aoci_from:
        # Default to parent commit if available
        chk = run_git(AOCI_REPO, "rev-parse", "--verify", "--quiet", f"{aoci_to}~1", check=False)
        if chk.returncode != 0:
            return data
        aoci_from = f"{aoci_to}~1"

    r_ns = run_git(AOCI_REPO, "diff", "--name-status", f"{aoci_from}..{aoci_to}", check=False)
    if r_ns.returncode != 0:
        return data

    for line in r_ns.stdout.splitlines():
        if not line.strip():
            continue
        parts = line.split("\t")
        status, path = parts[0], parts[-1]
        if is_dedicated(path):
            continue
        if not (
            path.startswith(".cursor/memory/features/")
            or path.startswith(".cursor/skills/")
            or path.startswith(".cursor/rules/")
        ):
            continue
        apps = classify_text(path)
        if not apps and path.startswith(".cursor/memory/features/") and not status.startswith("D"):
            # Inspect file title/first lines for app cues
            fp = AOCI_REPO / path
            if fp.is_file():
                head = fp.read_text(encoding="utf-8", errors="replace")[:800]
                apps = classify_text(head)
        for app in apps:
            data[app]["aoci_changes"].append(f"{status} `{path}`")
    return data


def render_markdown(
    rev_from: str,
    rev_to: str,
    aoci_from: str | None,
    aoci_to: str,
    mes_data: dict[str, dict[str, list[str]]],
    aoci_data: dict[str, dict[str, list[str]]],
) -> str:
    from_short = resolve_short_sha(MES_REPO, rev_from)
    to_short = resolve_short_sha(MES_REPO, rev_to)
    aoci_tip = resolve_short_sha(AOCI_REPO, aoci_to) if AOCI_REPO.is_dir() else "N/A"
    dist_tip = resolve_short_sha(DIST_REPO, "HEAD") if DIST_REPO.is_dir() else "N/A"

    lines: list[str] = [
        "# 上游私仓 PRO 六源变更雷达报告",
        "",
        f"- **主仓区间**：`{rev_from}` (`{from_short}`) .. `{rev_to}` (`{to_short}`)",
        f"- **AOCI 水位**：`{aoci_from or 'HEAD~1'}` .. `{aoci_to}` (`{aoci_tip}`)",
        f"- **Dist 水位**：`{dist_tip}`（仅作只读契约核对）",
        "",
        "## 命中概览",
        "",
        "| 应用编码 | 源码移出/删 | 迁移 | 单测 | 隐性钩子 | 文案键 | 更新日志 | AOCI | `.gitignore` |",
        "| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |",
    ]

    active_apps: list[str] = []
    for app in TRACKED_APPS:
        m = mes_data.get(app, {})
        a = aoci_data.get(app, {})
        counts = (
            len(m.get("source_moved_or_deleted", [])),
            len(m.get("migrations", [])),
            len(m.get("tests", [])),
            len(m.get("optional_pro_hooks", [])),
            len(m.get("locale_keys", [])),
            len(m.get("update_log_ids", [])),
            len(a.get("aoci_changes", [])),
            len(m.get("gitignore_rules", [])),
        )
        if any(counts):
            active_apps.append(app)
            lines.append(
                f"| `{app}` | {counts[0]} | {counts[1]} | {counts[2]} | {counts[3]} | "
                f"{counts[4]} | {counts[5]} | {counts[6]} | {counts[7]} |"
            )

    if not active_apps:
        lines.append("| （本区间无私仓 PRO / 行业包命中） | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |")

    lines.append("")
    dedicated_cnt = mes_data.get("_meta", {}).get("dedicated_skipped_count", ["0"])[0]
    lines.append(f"> 已自动跳过定制域（`haoligo`/`funide_oa` 等）变更路径：{dedicated_cnt} 条。")
    lines.append("")

    section_titles = (
        ("source_moved_or_deleted", "源码移出/删除预警"),
        ("gitignore_rules", "新增 `.gitignore` 规则"),
        ("migrations", "数据库迁移"),
        ("tests", "后端单测"),
        ("optional_pro_hooks", "宿主 `optional_pro` / 跨应用调用点"),
        ("update_log_ids", "更新日志 ID"),
        ("locale_keys", "新增/修改中文文案键（最多展示 25 条）"),
    )

    for app in active_apps:
        m = mes_data.get(app, {})
        a = aoci_data.get(app, {})
        lines.append(f"## `{app}`")
        lines.append("")
        for key, title in section_titles:
            items = m.get(key, [])
            if not items:
                continue
            lines.append(f"### {title}（{len(items)}）")
            limit = 25 if key == "locale_keys" else 50
            for item in items[:limit]:
                lines.append(f"- {item}")
            if len(items) > limit:
                lines.append(f"- ... 其余 {len(items) - limit} 条已省略")
            lines.append("")
        aoci_items = a.get("aoci_changes", [])
        if aoci_items:
            lines.append(f"### AOCI 记忆/Skill/规则变更（{len(aoci_items)}）")
            for item in aoci_items[:50]:
                lines.append(f"- {item}")
            lines.append("")

    unclassified = mes_data.get("_unclassified", {}).get("migrations", [])
    if unclassified:
        lines.append(f"## 未归类迁移（{len(unclassified)}，请人工复核是否涉及私仓表）")
        lines.append("")
        for item in unclassified:
            lines.append(f"- {item}")
        lines.append("")

    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="上游私仓 PRO 六源变更只读雷达")
    ap.add_argument("--from", dest="rev_from", required=True, help="上游主仓起始提交（如上轮清零水位）")
    ap.add_argument("--to", dest="rev_to", default="gitee/develop", help="上游主仓目标引用（默认 gitee/develop）")
    ap.add_argument("--aoci-from", default=None, help="kuaigeyun-aoci 起始提交（默认 HEAD~1）")
    ap.add_argument("--aoci-to", default="HEAD", help="kuaigeyun-aoci 目标引用（默认 HEAD）")
    ap.add_argument("--no-write", action="store_true", help="仅打印摘要到终端，不写 .tmp/pro-reverse/")
    args = ap.parse_args()

    mes_data = scan_mes_range(args.rev_from, args.rev_to)
    aoci_data = scan_aoci_range(args.aoci_from, args.aoci_to)
    report = render_markdown(args.rev_from, args.rev_to, args.aoci_from, args.aoci_to, mes_data, aoci_data)

    if not args.no_write:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        from_short = resolve_short_sha(MES_REPO, args.rev_from)
        to_short = resolve_short_sha(MES_REPO, args.rev_to)
        out_path = OUT_DIR / f"radar-{from_short}-to-{to_short}.md"
        out_path.write_text(report, encoding="utf-8", newline="\n")
        print(f"Radar report written to: {out_path.relative_to(ROOT).as_posix()}")
        print("(Remember to clean .tmp/ after closing out the review.)")

    # Print summary table to stdout
    in_summary = False
    for line in report.splitlines():
        if line.startswith("## 命中概览"):
            in_summary = True
        elif line.startswith("## ") and in_summary:
            break
        if in_summary:
            print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
