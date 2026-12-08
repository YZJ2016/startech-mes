#!/usr/bin/env python3
"""上游同步文件级台账审计工具。

用途：把「每轮同步都要重新评估所有上游变更文件」降为「只评估 sha 变化过的文件」。

台账文件：docs/06.upstream-sync/文件级台账.tsv（TSV，# 行为注释）。
列：upstream_path \t sha_at_eval \t verdict \t note

verdict 约定：
  tracked     已评估（详细取/缓置判定见提交级台账 docs/06.upstream-sync/台账.md）
  applied     已完整摘取/适配落地（相对 --to 处全部 diff 均已处置；局部摘取禁止记 applied）
  ported      跨架构异位移植落地（如上游 kuaizhizao/finance/** 移植至本地 kuaicaiwu/**，或迁移重编号）
  superset    本地已是超集，跳过
  deferred    缓置或局部摘取未完（--note 必填，记录剩余项/依赖簇）
  domain-out  真域外（客户专属 haoligo/chenao/lianzhi、fast-deploy 等），不摘；严禁将异位移植财务或通用 core/infra 混标

命令：
  audit   --from <sha> --to <sha>            输出区间内文件分类：NEW / REEVAL / DELETED / TRACKED / SKIP（tracked 占坑计入需评估）
  seed    --to <sha> <commit> [<commit>...]  把指定提交触及的文件按 --to 处 blob sha 登记为 tracked
  record  --to <sha> --verdict <v> [--note s] <path>...   记录/更新单文件判定
  compact --at <清零水位> [--dry-run]         推进清零水位后压缩台账（实跑遇残留 tracked 或台账.md 水位未对齐直接拒绝写盘）

典型一轮（在外层根仓执行）：
  python scripts/sync_upstream_audit.py audit --from <上轮tip> --to gitee/develop
  # 永远以 audit 输出为待办入口（勿直接按 TSV 存量行扫）；NEW/REEVAL 才是本轮真正要看的文件
  python scripts/sync_upstream_audit.py record --to gitee/develop --verdict applied <path>
  # 区间清零（需评估 0）推进水位后压缩台账，保持 TSV 长期有界：
  python scripts/sync_upstream_audit.py compact --at <本轮清零水位>
"""

from __future__ import annotations

import argparse
from collections import Counter
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MES_REPO = ROOT / "kuaigeyun-mes"
LEDGER = ROOT / "docs" / "06.upstream-sync" / "文件级台账.tsv"
LEDGER_MD = ROOT / "docs" / "06.upstream-sync" / "台账.md"

VERDICTS = ("tracked", "applied", "ported", "superset", "deferred", "domain-out")

HEADER = (
    "# 上游同步文件级台账（scripts/sync_upstream_audit.py 维护，勿手改列结构）\n"
    "# 列：upstream_path\tsha_at_eval\tverdict\tnote\n"
    "# verdict: tracked|applied|ported|superset|deferred|domain-out\n"
)

_FINANCE_PORT_SUBSTRINGS = (
    "apps/kuaizhizao/finance/",
    "apps/kuaizhizao/pages/finance-management/",
    "apps/kuaizhizao/services/finance/",
    "apps/kuaizhizao/types/finance/",
)
_FINANCE_PORT_BASENAMES = (
    "financeListCore.ts",
    "partnerStatementAmountUtils.ts",
    "pullReceiptFinanceLines.ts",
)
_SHARED_CORE_PREFIXES = (
    "riveredge-backend/src/core/",
    "riveredge-backend/src/infra/",
)

# 确定性纯域外规则（audit 自动归入 SKIP[rule-out]，compact 自动清理对应 TSV 冗余行，不误伤通用代码）
AUTO_DOMAIN_OUT_PREFIXES = (
    "fast-deploy/",
    "docs/apps/haoligo/",
    "riveredge-backend/src/apps/haoligo/",
    "riveredge-backend/tests/apps/haoligo/",
    "riveredge-frontend/src/apps/haoligo/",
    "riveredge-backend/src/apps/haolisales/",
    "riveredge-backend/tests/apps/haolisales/",
    "riveredge-frontend/src/apps/haolisales/",
    "riveredge-backend/src/apps/funide_oa/",
    "riveredge-backend/tests/apps/funide_oa/",
    "riveredge-frontend/src/apps/funide-oa/",
)
AUTO_DOMAIN_OUT_EXACT = frozenset({
    "riveredge-frontend/src/pages/system/dashboard/platformUpdateLogDedicated.ts",
})
AUTO_DOMAIN_OUT_REGEXES = (
    re.compile(r"^riveredge-backend/migrations/models/\d+_\d+_haoligo_.*\.py$"),
)


def is_auto_domain_out(path: str) -> bool:
    """命中确定性纯域外规则的路径，无需逐文件入册 TSV。"""
    if path in AUTO_DOMAIN_OUT_EXACT or path.startswith(AUTO_DOMAIN_OUT_PREFIXES):
        return True
    return any(rx.match(path) for rx in AUTO_DOMAIN_OUT_REGEXES)


def git(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "-c", "core.quotepath=false", *args],
        cwd=MES_REPO,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=check,
    )


def blob_sha(rev: str, path: str) -> str | None:
    """rev:path 的 blob sha；不存在返回 None。"""
    r = git("rev-parse", "--verify", "--quiet", f"{rev}:{path}", check=False)
    return r.stdout.strip() or None if r.returncode == 0 else None


def blob_shas_at(rev: str, paths: list[str]) -> dict[str, str]:
    """一次 ls-tree 批量取 rev 处各 path 的 blob sha（audit 热路径）。"""
    result: dict[str, str] = {}
    # Windows CreateProcess 命令行上限 ~32k，分批防 WinError 206
    for i in range(0, len(paths), 150):
        out = git(
            "ls-tree", "-r", "--format=%(objectname) %(path)",
            rev, "--", *paths[i : i + 150],
        ).stdout
        for line in out.splitlines():
            sha, _, path = line.partition(" ")
            result[path] = sha
    return result


def load_ledger() -> dict[str, list[str]]:
    rows: dict[str, list[str]] = {}
    if not LEDGER.exists():
        return rows
    for line in LEDGER.read_text(encoding="utf-8").splitlines():
        if not line or line.startswith("#"):
            continue
        parts = line.split("\t")
        if not parts[0].strip():
            continue
        parts += [""] * (4 - len(parts))
        rows[parts[0]] = parts[1:4]
    return rows


def _sanitize_tsv_note(note: str) -> str:
    return " ".join(str(note or "").replace("\t", " ").splitlines()).strip()


def save_ledger(rows: dict[str, list[str]]) -> None:
    body = "".join(
        f"{p}\t{v[0]}\t{v[1]}\t{_sanitize_tsv_note(v[2])}\n"
        for p, v in sorted(rows.items())
        if p.strip()
    )
    LEDGER.write_text(HEADER + body, encoding="utf-8")


def _warn_domain_out_risk(path: str) -> str | None:
    if any(sub in path for sub in _FINANCE_PORT_SUBSTRINGS) or path.endswith(_FINANCE_PORT_BASENAMES):
        return (
            f"[WARN] {path}: 疑似上游财务路径（本地权威为 apps/kuaicaiwu），"
            "若已异位移植请用 --verdict ported，勿混标 domain-out"
        )
    if path.startswith(_SHARED_CORE_PREFIXES):
        return (
            f"[WARN] {path}: 通用 core/infra 文件被标为 domain-out，"
            "请确认非随客户/财务域误标"
        )
    return None


def is_excluded_artifact(path: str) -> bool:
    """构建产物/依赖目录不入台账（上游 dist 已移出主仓，入册只会产生噪声行）。"""
    p = path.strip().strip('"')
    return "/dist/" in f"/{p}" or p.endswith((".gz", ".br")) or "node_modules/" in p


def changed_paths(frm: str, to: str) -> list[tuple[str, str]]:
    """from..to 的 name-status；返回 (status, to侧路径)。rename 取新路径。"""
    out = git("diff", "--name-status", "-M", frm, to, "--").stdout
    items: list[tuple[str, str]] = []
    for line in out.splitlines():
        cols = line.split("\t")
        if not cols[0]:
            continue
        status = cols[0][0]
        if not is_excluded_artifact(cols[-1]):
            items.append((status, cols[-1]))
    return items


def files_touched_by(commit: str) -> list[str]:
    out = git("show", "--format=", "--name-only", "-M", commit).stdout
    return [l for l in out.splitlines() if l.strip() and not is_excluded_artifact(l)]


def cmd_audit(args: argparse.Namespace) -> int:
    anc = git("merge-base", "--is-ancestor", args.frm, args.to, check=False)
    if anc.returncode != 0:
        print(
            f"[WARN] --from ({args.frm}) 不是 --to ({args.to}) 的祖先（可能参数顺序反了或上游 force-push 重写了历史），"
            "请先确认区间方向再评估！",
            file=sys.stderr,
        )
    rows = load_ledger()
    buckets: dict[str, list[tuple[str, str]]] = {
        "NEW": [], "REEVAL": [], "DELETED": [], "TRACKED": [], "SKIP": [],
    }
    items = changed_paths(args.frm, args.to)
    live = [p for s, p in items if s != "D" and p in rows and not is_auto_domain_out(p)]
    shas = blob_shas_at(args.to, live)
    for status, path in items:
        if is_auto_domain_out(path):
            buckets["SKIP"].append((path, "rule-out"))
            continue
        if status == "D":
            if path in rows and rows[path][0] == "DELETED":
                if rows[path][1] == "tracked":
                    buckets["TRACKED"].append((path, rows[path][1]))
                else:
                    buckets["SKIP"].append((path, rows[path][1]))
            else:
                buckets["DELETED"].append((path, rows.get(path, ["", "?", ""])[1]))
            continue
        if path not in rows:
            buckets["NEW"].append((path, "-"))
            continue
        sha = shas.get(path)
        if sha is None:
            if rows[path][0] == "DELETED":
                if rows[path][1] == "tracked":
                    buckets["TRACKED"].append((path, rows[path][1]))
                else:
                    buckets["SKIP"].append((path, rows[path][1]))
            else:
                buckets["DELETED"].append((path, rows[path][1]))
        elif sha == rows[path][0]:
            if rows[path][1] == "tracked":
                buckets["TRACKED"].append((path, rows[path][1]))
            else:
                buckets["SKIP"].append((path, rows[path][1]))
        else:
            buckets["REEVAL"].append((path, rows[path][1]))
    for name in ("NEW", "REEVAL", "DELETED", "TRACKED", "SKIP"):
        bucket_items = buckets[name]
        breakdown = ""
        if name in ("REEVAL", "SKIP") and bucket_items:
            counts = Counter(v for _, v in bucket_items)
            breakdown = " [" + ", ".join(f"{k}:{counts[k]}" for k in sorted(counts)) + "]"
        print(f"\n== {name} ({len(bucket_items)}){breakdown} ==")
        for path, verdict in bucket_items:
            print(f"  {verdict:>10}  {path}")
    tracked_in_range = len(buckets["TRACKED"])
    need = len(buckets["NEW"]) + len(buckets["REEVAL"]) + len(buckets["DELETED"]) + tracked_in_range
    tracked_note = f"（含 tracked 占坑 {tracked_in_range}）" if tracked_in_range else ""
    print(f"\n需评估 {need}{tracked_note}；可跳 {len(buckets['SKIP'])}")
    in_range_tracked_paths = {p for p, _ in buckets["TRACKED"]}
    outside_tracked = sum(
        1 for p, v in rows.items() if v[1] == "tracked" and p not in in_range_tracked_paths
    )
    if outside_tracked:
        print(
            f"[WARN] TSV 全局还存在 {outside_tracked} 条区间外 tracked 占坑行（tracked 不得作为终态遗留），请一并改判清零",
            file=sys.stderr,
        )
    skip_deferred = sum(1 for _, v in buckets["SKIP"] if v == "deferred")
    if skip_deferred:
        print(
            f"[WARN] SKIP 中仍含 {skip_deferred} 条未闭环 deferred 行，"
            "请核对本轮是否收口或继续延留，切勿视同已完成忽略",
            file=sys.stderr,
        )
    return 0


def cmd_seed(args: argparse.Namespace) -> int:
    rows = load_ledger()
    added = skipped = 0
    for commit in args.commits:
        for path in files_touched_by(commit):
            if path in rows:
                skipped += 1
                continue
            sha = blob_sha(args.to, path)
            rows[path] = [sha or "DELETED", "tracked", f"seed from {commit[:10]}"]
            added += 1
    save_ledger(rows)
    print(f"seed: +{added} 行，已有 {skipped} 跳过（sha 记自 {args.to[:10]}）")
    return 0


def cmd_record(args: argparse.Namespace) -> int:
    rows = load_ledger()
    cleaned_paths: list[str] = []
    for raw in args.paths:
        path = raw.strip()
        if not path or path.startswith("#") or any(ch in path for ch in ("\t", "\r", "\n")):
            print(f"[ERROR] 非法路径（空/注释/含制表符或换行）: {raw!r}", file=sys.stderr)
            return 2
        cleaned_paths.append(path)
    if args.verdict == "deferred":
        missing_note = [
            p for p in cleaned_paths
            if not (args.note.strip() if args.note is not None else (rows.get(p, ["", "", ""])[2].strip()))
        ]
        if missing_note:
            print(
                "[ERROR] verdict=deferred 必须提供非空 --note（写明剩余项或缓置理由，防止局部摘取失踪）",
                file=sys.stderr,
            )
            return 2
        if args.note is None:
            reused = [p for p in cleaned_paths if rows.get(p, ["", "", ""])[2].strip()]
            if reused:
                print(
                    f"[WARN] {len(reused)} 条 deferred 记录未传 --note，将沿用旧 note；"
                    "若剩余项已变化请显式传入新 --note",
                    file=sys.stderr,
                )
    for path in cleaned_paths:
        if args.verdict == "domain-out":
            warn = _warn_domain_out_risk(path)
            if warn:
                print(warn, file=sys.stderr)
        sha = blob_sha(args.to, path)
        if sha is None and args.verdict != "domain-out":
            print(
                f"[WARN] {path}: 在 {args.to} 中不存在（将记为 DELETED）；请确认不是把本地异位路径（如 apps/kuaicaiwu）误写为 upstream_path",
                file=sys.stderr,
            )
        old = rows.get(path)
        note = args.note if args.note is not None else (old[2] if old else "")
        rows[path] = [sha or "DELETED", args.verdict, note]
    save_ledger(rows)
    print(f"record: {len(cleaned_paths)} 行 verdict={args.verdict}")
    return 0


def cmd_compact(args: argparse.Namespace) -> int:
    """按已清零水位压缩 TSV，保持台账长期有界。

    规则：
    1. 清理在 --at 水位已不存在的上游路径（历史 DELETED 僵尸行；deferred / tracked 不自动清理）；
    2. 清理命中确定性 AUTO_DOMAIN_OUT 规则的非 deferred / 非 tracked 行（audit 自动跳过）；
    3. 折叠已与 --at 水位 blob SHA 完全一致的 applied 行（水位已吞并，仅轮次内作断点缓存）；
       若某 applied 行的 sha 与 --at 不一致（未结清或过期），保留并告警，防止误删；
    4. 永久保留所有存活的 deferred / superset / ported / 特例 domain-out 行；
    5. 硬门禁（fail-closed）：实跑遇残留 tracked > 0、台账.md 缺失/无有效水位、或台账.md 水位与 --at 不一致，直接拒绝写盘（exit 2）。
    """
    ver = git("rev-parse", "--verify", "--quiet", f"{args.at}^{{commit}}", check=False)
    if ver.returncode != 0:
        print(f"[ERROR] 无效水位 commit: {args.at}", file=sys.stderr)
        return 2
    at_full_sha = ver.stdout.strip()

    blockers: list[str] = []
    ledger_md_label = (
        LEDGER_MD.relative_to(ROOT).as_posix() if LEDGER_MD.is_relative_to(ROOT) else str(LEDGER_MD)
    )
    if not LEDGER_MD.is_file():
        blockers.append(
            f"缺失 {ledger_md_label}，无法核验当前清零水位，禁止实跑 compact"
        )
    else:
        wm_match = re.search(
            r"当前清零水位\*\*\s*\|\s*`([0-9a-f]{7,40})`",
            LEDGER_MD.read_text(encoding="utf-8"),
        )
        if not wm_match:
            blockers.append(
                f"{ledger_md_label} 未找到合法的 `当前清零水位` 条目，无法核验水位对齐"
            )
        else:
            wm_sha = wm_match.group(1)
            wm_ver = git("rev-parse", "--verify", "--quiet", f"{wm_sha}^{{commit}}", check=False)
            wm_full_sha = wm_ver.stdout.strip() if wm_ver.returncode == 0 else wm_sha
            if wm_full_sha != at_full_sha:
                blockers.append(
                    f"台账.md 当前清零水位 ({wm_sha}) 与 --at ({args.at[:10]}) 不一致！"
                    "请先将新水位写入 docs/06.upstream-sync/台账.md 后再实跑 compact，防止假清零"
                )

    out = git("ls-tree", "-r", "--format=%(objectname) %(path)", args.at).stdout
    live_tree: dict[str, str] = {}
    for line in out.splitlines():
        sha, _, path = line.partition(" ")
        live_tree[path] = sha

    rows = load_ledger()
    kept: dict[str, list[str]] = {}
    dropped_dead = 0
    dropped_rule = 0
    dropped_applied = 0
    kept_mismatched_applied: list[str] = []

    for path, val in rows.items():
        sha, verdict, note = val
        if path not in live_tree:
            if verdict in ("deferred", "tracked"):
                kept[path] = val
            else:
                dropped_dead += 1
            continue
        if is_auto_domain_out(path) and verdict not in ("deferred", "tracked"):
            dropped_rule += 1
            continue
        if verdict == "applied":
            if sha == live_tree[path]:
                dropped_applied += 1
                continue
            kept_mismatched_applied.append(path)
            kept[path] = val
            continue
        kept[path] = val

    if kept_mismatched_applied:
        print(
            f"[WARN] 保留 {len(kept_mismatched_applied)} 条 sha 与 {args.at[:10]} 不一致的 applied 行"
            "（可能属于更高 tip 或旧水位未刷新），请核对：",
            file=sys.stderr,
        )
        for p in kept_mismatched_applied[:10]:
            print(f"  {p}", file=sys.stderr)

    kept_counts = Counter(v[1] for v in kept.values())
    tracked_left = kept_counts.get("tracked", 0)
    if tracked_left:
        blockers.append(
            f"TSV 仍含 {tracked_left} 条未闭环 tracked 占坑行（tracked 不得作为终态遗留），"
            "请先完成评估改判再推进水位收口"
        )
    mode = "[DRY-RUN] " if args.dry_run else ""
    print(
        f"{mode}compact @{args.at[:10]}: {len(rows)} -> {len(kept)} 行 "
        f"(移除死行 {dropped_dead} / 规则域外 {dropped_rule} / 已落水位 applied {dropped_applied})"
    )
    print("保留构成:", dict(sorted(kept_counts.items())))
    if blockers:
        tag = "WARN" if args.dry_run else "ERROR"
        for msg in blockers:
            print(f"[{tag}] {msg}", file=sys.stderr)
        if not args.dry_run:
            print("[ERROR] 命中硬门禁，已拒绝写入文件级台账.tsv（请先清零 tracked 并同步台账.md 水位）", file=sys.stderr)
            return 2
    if not args.dry_run:
        save_ledger(kept)
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("audit", help="区间内变更文件五分类（NEW/REEVAL/DELETED/TRACKED/SKIP）")
    p.add_argument("--from", dest="frm", required=True)
    p.add_argument("--to", required=True)
    p.set_defaults(fn=cmd_audit)

    p = sub.add_parser("seed", help="按提交触及文件登记 tracked")
    p.add_argument("--to", required=True)
    p.add_argument("commits", nargs="+")
    p.set_defaults(fn=cmd_seed)

    p = sub.add_parser("record", help="记录单文件判定")
    p.add_argument("--to", required=True)
    p.add_argument("--verdict", required=True, choices=list(VERDICTS))
    p.add_argument("--note", default=None)
    p.add_argument("paths", nargs="+")
    p.set_defaults(fn=cmd_record)

    p = sub.add_parser("compact", help="推进清零水位后压缩台账（移除死行、规则域外与已落水位 applied）")
    p.add_argument("--at", required=True, help="当前已清零的水位 commit")
    p.add_argument("--dry-run", action="store_true", help="仅预览压缩结果，不写盘")
    p.set_defaults(fn=cmd_compact)

    args = ap.parse_args()
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
