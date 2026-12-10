#!/usr/bin/env python3
"""跨仓约束与文档治理一致性校验脚本（零外部依赖）。

检查外层根仓（startech-mes）与业务主仓（kuaigeyun-mes）之间的：
1. 跨仓入口指针与 AOCI 边界完整性
2. 主仓 .cursor/rules/*.mdc 上游硬编码防回流、死 glob、断链 skill 引用与 frontmatter 规范
3. 上游同步唯一真源（docs/upstream-sync/）与文件级台账 TSV 格式/verdict 合法性
4. 外层 docs/ 目录白名单、spec/manual 编号唯一性与 .gitignore 覆盖
5. 主仓重复 skills 目录与异常残留文件

用法：
  python scripts/check_governance_consistency.py
  python scripts/check_governance_consistency.py --sync-rules-index   # 根据 .cursor/rules/ 与 .agents/skills/ 重新生成 docs/00.rules-index.md
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KM = ROOT / "kuaigeyun-mes"

VALID_VERDICTS = {"tracked", "applied", "ported", "superset", "deferred", "domain-out"}
ALLOWED_ROOT_DOC_DIRS = {
    "01.temlplates",
    "02.requirements",
    "03.design",
    "04.specs",
    "05.manuals",
    "06.upstream-sync",
    "superpowers",
}
LEGACY_ROUTE_MARKER = "<!-- BEGIN GENERATED LEGACY ROUTES -->"
ROUTE_HEADER = "| 标识 | 适用路径 | 场景 | 必读正文 |"
DOC_LINK = re.compile(r"\[[^\]]+\]\(([^()#]+\.md)(?:#[^()]*)?\)")

FORBIDDEN_RULE_PATTERNS = [
    (r"D:\\kuaigeyun-pro", "上游本机绝对路径 D:\\kuaigeyun-pro"),
    (r"E:\\AI-Memory", "上游本机 Vault 路径 E:\\AI-Memory"),
    (r"https://gitee\.com/kuaigeyun/kuaigeyun\.git", "上游 gitee HTTPS 推送地址"),
    (r"\bobsidian-memory\b", "上游本机 MCP obsidian-memory"),
    (r"\baoci-(?:client|pro)\b", "上游三仓 AOCI MCP 假设（本仓单仓聚合）"),
    (r"riveredge-app/mobile", "上游 Junction 死路径 riveredge-app/mobile"),
    (r"(?<!kuaigeyun-aoci/)\.cursor/skills/", "旧 Skills 路径 .cursor/skills/（已迁至开放标准目录 .agents/skills/）"),
]


class Reporter:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def err(self, section: str, msg: str) -> None:
        self.errors.append(f"[FAIL][{section}] {msg}")

    def warn(self, section: str, msg: str) -> None:
        self.warnings.append(f"[WARN][{section}] {msg}")


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _extract_frontmatter_field(fm: str, key: str) -> str:
    """提取 YAML frontmatter 中的单行或 >- 折叠多行字段。"""
    lines = fm.splitlines()
    for i, line in enumerate(lines):
        m = re.match(rf"^{re.escape(key)}:\s*(.*)$", line)
        if not m:
            continue
        val = m.group(1).strip()
        if val in (">-", ">", "|-", "|"):
            parts: list[str] = []
            for nxt in lines[i + 1 :]:
                if re.match(r"^[A-Za-z0-9_\-]+:\s*", nxt):
                    break
                if nxt.strip():
                    parts.append(nxt.strip())
            return " ".join(parts)
        return val.strip("\"'")
    return ""


def render_rules_index() -> str:
    """从 .cursor/rules/*.mdc 与 .agents/skills/*/SKILL.md 自动生成跨工具路由索引。"""
    rules_dir = ROOT / ".cursor" / "rules"
    skills_dir = ROOT / ".agents" / "skills"

    groups: dict[str, list[tuple[str, str, str]]] = {
        "always": [],
        "frontend": [],
        "backend": [],
        "mobile": [],
        "other": [],
    }
    for f in sorted(rules_dir.glob("*.mdc")):
        txt = read_text(f)
        m = re.match(r"^---\r?\n(.*?)\r?\n---", txt, re.DOTALL)
        fm = m.group(1) if m else ""
        desc = _extract_frontmatter_field(fm, "description") or f.stem
        globs = _extract_frontmatter_field(fm, "globs")
        always = _extract_frontmatter_field(fm, "alwaysApply").lower() == "true"
        item = (f.name, desc.replace("|", "\\|"), globs.replace("|", "\\|"))
        if always:
            groups["always"].append(item)
        elif "riveredge-frontend" in globs:
            groups["frontend"].append(item)
        elif "riveredge-backend" in globs:
            groups["backend"].append(item)
        elif "riveredge-app-mobile" in globs:
            groups["mobile"].append(item)
        else:
            groups["other"].append(item)

    tracked_skills: set[str] = set()
    try:
        listed = subprocess.run(
            ["git", "ls-files", "-z", "--", ".agents/skills"],
            cwd=ROOT,
            check=False,
            capture_output=True,
        )
        for rel in listed.stdout.decode("utf-8", errors="replace").split("\0"):
            if rel.replace("\\", "/").endswith("/SKILL.md"):
                tracked_skills.add(rel.replace("\\", "/"))
    except OSError:
        tracked_skills = set()

    skills: list[tuple[str, str]] = []
    if skills_dir.is_dir():
        for sk in sorted(skills_dir.glob("*/SKILL.md")):
            if sk.relative_to(ROOT).as_posix() not in tracked_skills:
                continue
            txt = read_text(sk)
            m = re.match(r"^---\r?\n(.*?)\r?\n---", txt, re.DOTALL)
            fm = m.group(1) if m else ""
            name = _extract_frontmatter_field(fm, "name") or sk.parent.name
            desc = _extract_frontmatter_field(fm, "description")
            if not desc:
                first_h = next((l.lstrip("# ").strip() for l in txt.splitlines() if l.strip().startswith("#")), name)
                desc = first_h
            if len(desc) > 110:
                desc = desc[:107].rstrip() + "..."
            skills.append((sk.parent.name, desc.replace("|", "\\|")))

    out: list[str] = [
        "# 跨工具规则与 Skills 路由索引（自动生成）",
        "",
        "> **AUTO-GENERATED — 禁止手改**：由 `python scripts/check_governance_consistency.py --sync-rules-index` 从 `.cursor/rules/*.mdc` 与已跟踪的 `.agents/skills/*/SKILL.md` 自动生成。未跟踪的本地副本不进入本索引。",
        "> **多工具使用方式**：",
        "> - **Cursor**：自动按 `globs` / `alwaysApply` 加载 `.cursor/rules/*.mdc`，并原生自动发现 `.agents/skills/`。",
        "> - **Antigravity / Codex**：原生自动发现 `.agents/skills/`；修改 `kuaigeyun-mes/` 代码前，请按下方分组读取命中改动目录的 `.cursor/rules/*.mdc` 原文。",
        "> - **Devin**：通过本索引按需读取对应 `.cursor/rules/*.mdc` 与 `.agents/skills/*/SKILL.md`。",
        "",
    ]

    def append_rule_table(title: str, rows: list[tuple[str, str, str]], show_globs: bool) -> None:
        if not rows:
            return
        out.append(f"## {title}（{len(rows)}）")
        out.append("")
        if show_globs:
            out.append("| 规则文件 | 适用范围（`globs`） | 摘要 |")
            out.append("| --- | --- | --- |")
            for name, desc, gl in rows:
                out.append(f"| [`.cursor/rules/{name}`](../.cursor/rules/{name}) | `{gl}` | {desc} |")
        else:
            out.append("| 规则文件 | 摘要 |")
            out.append("| --- | --- |")
            for name, desc, _ in rows:
                out.append(f"| [`.cursor/rules/{name}`](../.cursor/rules/{name}) | {desc} |")
        out.append("")

    append_rule_table("1. 全局必守规则（alwaysApply）", groups["always"], show_globs=False)
    append_rule_table("2. PC 前端规则（riveredge-frontend）", groups["frontend"], show_globs=True)
    append_rule_table("3. 后端规则（riveredge-backend）", groups["backend"], show_globs=True)
    append_rule_table("4. 移动端规则（uni-app x）", groups["mobile"], show_globs=True)
    append_rule_table("5. 其他按域规则", groups["other"], show_globs=True)

    out.append(f"## 6. 业务 Skills（`.agents/skills/`，共 {len(skills)} 个）")
    out.append("")
    out.append("| Skill | 路径 | 适用场景 |")
    out.append("| --- | --- | --- |")
    for folder, desc in skills:
        out.append(f"| `{folder}` | [`.agents/skills/{folder}/SKILL.md`](../.agents/skills/{folder}/SKILL.md) | {desc} |")
    out.append("")
    index = ROOT / "docs" / "00.rules-index.md"
    if index.is_file():
        existing = read_text(index)
        if LEGACY_ROUTE_MARKER in existing:
            prefix = existing.split(LEGACY_ROUTE_MARKER, 1)[0]
            return prefix + LEGACY_ROUTE_MARKER + "\n\n" + "\n".join(out)
    return "\n".join(out)


def check_markdown_routes(rep: Reporter, root: Path, text: str) -> None:
    """核对已切换到普通 Markdown 的正式路由及 Cursor 适配器。"""
    sec = "markdown-routes"
    route_text = text.split(LEGACY_ROUTE_MARKER, 1)[0]
    if ROUTE_HEADER not in route_text:
        rep.err(sec, "缺少 Markdown 路由表")
        return
    rows = route_text.split(ROUTE_HEADER, 1)[1].lstrip("\n").splitlines()[1:]
    seen: set[str] = set()
    for row in rows:
        if not row.startswith("|"):
            break
        fields = [field.strip() for field in row.strip("|").split("|")]
        if len(fields) != 4 or not all(fields):
            rep.err(sec, f"路由必须包含四列: {row}")
            continue
        key, scope, _, required = fields
        if not re.fullmatch(r"[a-z0-9-]+", key):
            rep.err(sec, f"无效路由标识: {key}")
            continue
        if key in seen:
            rep.err(sec, f"重复路由标识: {key}")
        seen.add(key)
        if scope != "全局":
            for pattern in re.split(r",(?=[^{}]*(?:\{|$))", scope):
                head = re.split(r"[*?\[\{]", pattern.strip(), maxsplit=1)[0]
                prefix = head.rstrip("/")
                if not prefix:
                    rep.err(sec, f"{key} 路由范围不存在: {pattern}")
                    continue
                if head.endswith("/"):
                    candidate = root / prefix
                elif re.search(r"[*?\[\{]", pattern):
                    candidate = (root / prefix).parent
                else:
                    candidate = root / prefix
                if not candidate.resolve().is_relative_to(root) or not candidate.exists():
                    rep.err(sec, f"{key} 路由范围不存在: {pattern}")
        targets = {(root / "docs" / link).resolve() for link in DOC_LINK.findall(required)}
        if not targets or any(not path.is_relative_to(root / "docs") or not path.is_file() for path in targets):
            rep.err(sec, f"{key} 必读正文不存在或不在外层 docs: {required}")
        adapter = root / ".cursor" / "rules" / f"{key}.mdc"
        if not adapter.is_file():
            continue
        adapter_text = read_text(adapter)
        fm = re.match(r"^---\n(.*?)\n---\n", adapter_text, re.DOTALL)
        if not fm:
            rep.err(sec, f"{key} Cursor 适配器缺少 frontmatter")
            continue
        adapter_scope = (
            "全局" if _extract_frontmatter_field(fm[1], "alwaysApply") == "true"
            else _extract_frontmatter_field(fm[1], "globs")
        )
        if scope != adapter_scope:
            rep.err(sec, f"{key} Cursor 适配范围不一致")
        links = {(adapter.parent / link).resolve() for link in DOC_LINK.findall(adapter_text[fm.end():])}
        if links != targets:
            rep.err(sec, f"{key} Cursor 适配正文不一致")
    if not seen:
        rep.err(sec, "Markdown 路由表没有有效条目")


def check_entrypoints(rep: Reporter) -> None:
    sec = "entrypoints"
    required = [
        ROOT / "AGENTS.md",
        ROOT / "CLAUDE.MD",
        ROOT / "GEMINI.MD",
        ROOT / "docs" / "00.doc-map.md",
        ROOT / "docs" / "00.rules-index.md",
    ]
    for p in required:
        if not p.is_file():
            rep.err(sec, f"缺失必需入口文件: {p.relative_to(ROOT)}")

    # Project instructions are loaded from the outer workspace root.
    for redundant in ("AGENTS.md", "CLAUDE.md", "GEMINI.md"):
        if (KM / redundant).exists():
            rep.err(sec, f"主仓不应保留冗余入口 kuaigeyun-mes/{redundant}（项目统一从外层根仓打开）")

    for name in ("CLAUDE.MD", "GEMINI.MD"):
        p = ROOT / name
        if p.is_file():
            txt = read_text(p)
            if "[AGENTS.md](AGENTS.md)" not in txt:
                rep.err(sec, f"外层 {name} 须使用准确大小写链接 `[AGENTS.md](AGENTS.md)`")

    root_agents = ROOT / "AGENTS.md"
    if root_agents.is_file():
        txt = read_text(root_agents)
        if "chore: build-web sync" in txt:
            rep.err(sec, "外层 AGENTS.md 仍含已废弃的 `chore: build-web sync` 提交 dist 描述")
        if "必须从本根仓打开" not in txt and "必须从根仓打开" not in txt:
            rep.err(sec, "外层 AGENTS.md 未声明「整个项目必须从根仓打开」硬约束")
        if "docs/00.doc-map.md" not in txt:
            rep.err(sec, "外层 AGENTS.md 未链接 docs/00.doc-map.md")
        if "docs/00.rules-index.md" not in txt:
            rep.err(sec, "外层 AGENTS.md 未链接跨工具规则路由表 docs/00.rules-index.md")
        if "docs/06.upstream-sync/SOP.md" not in txt:
            rep.err(sec, "外层 AGENTS.md 未指向同步规程 docs/06.upstream-sync/SOP.md")
        if "docs/06.upstream-sync/台账.md" not in txt:
            rep.err(sec, "外层 AGENTS.md 未指向新同步真源 docs/06.upstream-sync/台账.md")
        if "scripts/sync_upstream_audit.py" not in txt:
            rep.err(sec, "外层 AGENTS.md 未指向外层同步脚本 scripts/sync_upstream_audit.py")
        if "`.tmp/`" not in txt:
            rep.err(sec, "外层 AGENTS.md 未声明唯一临时工作目录 `.tmp/` 规范")


def check_cursor_rules(rep: Reporter) -> None:
    sec = "cursor-rules"
    if (KM / ".cursor" / "rules").exists():
        rep.err(sec, "主仓不应存在平行规则目录 kuaigeyun-mes/.cursor/rules/（已统一收口至根仓 .cursor/rules/）")
    if (KM / ".cursor" / "skills").exists():
        rep.err(sec, "主仓不应存在平行 Skills 目录 kuaigeyun-mes/.cursor/skills/（已统一收口至根仓 .agents/skills/）")
    if (ROOT / ".cursor" / "skills").exists():
        rep.err(sec, "根仓不应保留旧目录 .cursor/skills/（已迁至开放标准目录 .agents/skills/）")

    skills_dir = ROOT / ".agents" / "skills"
    if not skills_dir.is_dir() or not any(skills_dir.glob("*/SKILL.md")):
        rep.err(sec, "缺失根仓开放标准业务 Skills 目录 .agents/skills/*/SKILL.md")

    rules_dir = ROOT / ".cursor" / "rules"
    if not rules_dir.is_dir():
        rep.err(sec, "缺失根仓规则目录 .cursor/rules")
        return

    mdc_files = sorted(rules_dir.glob("*.mdc"))
    if len(mdc_files) < 2:
        rep.err(sec, "根仓 .cursor/rules 下规则数量异常（应含 karpathy-guidelines.mdc 及业务规则）")
        return

    for f in mdc_files:
        rel = f.relative_to(ROOT).as_posix()
        txt = read_text(f)

        # Frontmatter check
        m = re.match(r"^---\r?\n(.*?)\r?\n---", txt, re.DOTALL)
        if not m:
            rep.err(sec, f"{rel} 缺少 YAML frontmatter")
        else:
            fm = m.group(1)
            if "description:" not in fm:
                rep.err(sec, f"{rel} frontmatter 缺少 description")
            if "alwaysApply:" not in fm:
                rep.err(sec, f"{rel} frontmatter 缺少 alwaysApply")
            gm = re.search(r"^globs:\s*(.+)$", fm, re.M)
            if gm:
                gval = gm.group(1).strip()
                if gval.startswith(("riveredge-frontend/", "riveredge-backend/", "kuaigeyun-client/")):
                    rep.err(sec, f"{rel} 的 globs `{gval}` 缺少 `kuaigeyun-mes/` 根仓前缀")

        # Forbidden upstream/dead-path patterns
        for pattern, reason in FORBIDDEN_RULE_PATTERNS:
            if re.search(pattern, txt):
                rep.err(sec, f"{rel} 命中禁止模式（{reason}）")

        # Verify every referenced .agents/skills/<name>/SKILL.md exists under ROOT/.agents/skills/
        for sm in re.finditer(r"(?<!kuaigeyun-mes/)\.agents/skills/([A-Za-z0-9_\-]+/SKILL\.md)", txt):
            skill_target = ROOT / ".agents" / "skills" / sm.group(1)
            if not skill_target.is_file():
                rep.err(sec, f"{rel} 引用了不存在的 Skill: .agents/skills/{sm.group(1)}")

    # Verify docs/00.rules-index.md matches auto-generated content (zero drift)
    rules_index = ROOT / "docs" / "00.rules-index.md"
    if rules_index.is_file():
        expected = render_rules_index()
        actual = read_text(rules_index).replace("\r\n", "\n")
        check_markdown_routes(rep, ROOT, actual)
        if actual != expected:
            rep.err(
                sec,
                "docs/00.rules-index.md 与当前 .cursor/rules/ 或 .agents/skills/ 不同步，"
                "请运行 `python scripts/check_governance_consistency.py --sync-rules-index` 刷新",
            )

    # Core memory principles sanity check
    for rel_mem in (
        "README.md",
        "principles/mes-vault-index.md",
        "principles/three-repo-map.md",
        "principles/new-pc-page-hard-gate.md",
        "principles/code-push-routing.md",
        "principles/aoci-git-commit.md",
        "principles/feature-delivery.md",
        "principles/memory-note-format.md",
    ):
        p = KM / ".cursor" / "memory" / rel_mem
        if not p.is_file():
            rep.err(sec, f"缺失核心记忆入口: kuaigeyun-mes/.cursor/memory/{rel_mem}")
            continue
        txt = read_text(p)
        for pattern, reason in FORBIDDEN_RULE_PATTERNS:
            if re.search(pattern, txt):
                rep.err(sec, f"kuaigeyun-mes/.cursor/memory/{rel_mem} 命中禁止模式（{reason}）")


def check_upstream_sync_ssot(rep: Reporter) -> None:
    sec = "upstream-sync"
    if (ROOT / "docs" / "handoff").exists():
        rep.err(sec, "外层仍存在已废弃并列目录 docs/handoff/（应归档于 docs/06.upstream-sync/archive/）")

    # No parallel sync docs or audit script inside kuaigeyun-mes
    if (KM / "docs" / "upstream-sync").exists():
        rep.err(sec, "主仓不应存在平行同步目录 kuaigeyun-mes/docs/upstream-sync/（已统一收口到外层 docs/06.upstream-sync/）")

    legacy_sync_files = list((KM / "docs").glob("上游同步*"))
    if legacy_sync_files:
        names = ", ".join(p.name for p in legacy_sync_files)
        rep.err(sec, f"主仓 docs/ 根目录仍残留旧同步文件: {names}")

    legacy_script = KM / "riveredge-backend" / "scripts" / "sync_upstream_audit.py"
    if legacy_script.exists():
        rep.err(sec, "主仓仍残留旧同步脚本 kuaigeyun-mes/riveredge-backend/scripts/sync_upstream_audit.py（已迁至外层 scripts/）")

    sync_dir = ROOT / "docs" / "06.upstream-sync"
    sop_md = sync_dir / "SOP.md"
    ledger_md = sync_dir / "台账.md"
    ledger_tsv = sync_dir / "文件级台账.tsv"
    if not sop_md.is_file():
        rep.err(sec, "缺失上游同步规程 docs/06.upstream-sync/SOP.md")
    else:
        sop_txt = read_text(sop_md)
        if "上游私仓 PRO 应用逆向推理" not in sop_txt:
            rep.err(sec, "docs/06.upstream-sync/SOP.md 缺少「上游私仓 PRO 应用逆向推理与本地复刻规范」章节")
    if not ledger_md.is_file():
        rep.err(sec, "缺失唯一现行提交级台账 docs/06.upstream-sync/台账.md")
    if not ledger_tsv.is_file():
        rep.err(sec, "缺失唯一现行文件级台账 docs/06.upstream-sync/文件级台账.tsv")

    # No unexpected active files beside SOP.md, 台账.md and 文件级台账.tsv
    if sync_dir.is_dir():
        top_files = sorted(p.name for p in sync_dir.iterdir() if p.is_file())
        unexpected = [n for n in top_files if n not in {"SOP.md", "台账.md", "文件级台账.tsv"}]
        if unexpected:
            rep.err(sec, f"docs/06.upstream-sync/ 根目录只允许 SOP.md、台账.md 与 文件级台账.tsv，发现多余文件: {unexpected}")

    # Root scripts/sync_upstream_audit.py points to root LEDGER and kuaigeyun-mes MES_REPO
    audit_script = ROOT / "scripts" / "sync_upstream_audit.py"
    if audit_script.is_file():
        txt = read_text(audit_script)
        if 'ROOT / "docs" / "06.upstream-sync" / "文件级台账.tsv"' not in txt:
            rep.err(sec, "scripts/sync_upstream_audit.py 的 LEDGER 路径未指向 docs/06.upstream-sync/文件级台账.tsv")
        if 'MES_REPO = ROOT / "kuaigeyun-mes"' not in txt:
            rep.err(sec, "scripts/sync_upstream_audit.py 未将 MES_REPO 绑定到 kuaigeyun-mes")
        if "def cmd_compact(" not in txt:
            rep.err(sec, "scripts/sync_upstream_audit.py 缺少 compact 压缩子命令")
    else:
        rep.err(sec, "缺失外层同步脚本 scripts/sync_upstream_audit.py")

    # Validate 台账.md watermark existence, bounded size, and forbid stale refs
    if ledger_md.is_file():
        md_txt = read_text(ledger_md)
        md_line_cnt = len(md_txt.splitlines())
        if md_line_cnt > 250:
            rep.warn(sec, f"docs/06.upstream-sync/台账.md 当前 {md_line_cnt} 行（>250），请将更早批次滚入 archive/台账-YYYY-MM.md")
        md_header = md_txt.split("## 近轮收口记录", 1)[0]
        for bad_ref, reason in (
            ("AGENTS.md`「上游同步」第 8 条", "旧章节号已迁入 SOP.md"),
            ("docs/上游同步-", "旧同步文档路径已迁入 archive/"),
        ):
            if bad_ref in md_txt:
                rep.err(sec, f"docs/06.upstream-sync/台账.md 含失效/冲突引用 `{bad_ref}`（{reason}）")
        if "git cherry -v" in md_header:
            rep.err(sec, "docs/06.upstream-sync/台账.md 头部仍含旧 `git cherry -v` 工作流（已由 scripts/sync_upstream_audit.py 取代）")
        wm = re.search(r"当前清零水位\*\*\s*\|\s*`([0-9a-f]{7,40})`", md_txt)
        if not wm:
            rep.err(sec, "docs/06.upstream-sync/台账.md 缺少 `当前清零水位` 表格条目")
        else:
            wm_sha = wm.group(1)
            r = subprocess.run(
                ["git", "rev-parse", "--verify", "--quiet", f"{wm_sha}^{{commit}}"],
                cwd=KM,
                capture_output=True,
                text=True,
            )
            if r.returncode != 0:
                rep.err(sec, f"台账.md 声明的当前清零水位 `{wm_sha}` 在 kuaigeyun-mes git 对象库中不存在")

    # Validate TSV rows (strict 40-hex blob SHA or DELETED, no quoted/escaped paths, valid verdict)
    if ledger_tsv.is_file():
        bad_rows = 0
        data_row_cnt = 0
        tracked_cnt = 0
        sha40_re = re.compile(r"^[0-9a-f]{40}$")
        for lineno, line in enumerate(read_text(ledger_tsv).splitlines(), start=1):
            if not line or line.startswith("#"):
                continue
            data_row_cnt += 1
            parts = line.split("\t")
            path_col = parts[0] if len(parts) > 0 else ""
            sha_col = parts[1] if len(parts) > 1 else ""
            verdict_col = parts[2] if len(parts) > 2 else ""
            if verdict_col == "tracked":
                tracked_cnt += 1
            reason = None
            if len(parts) < 3 or not path_col.strip():
                reason = "列数不足或路径为空"
            elif path_col.startswith('"') or path_col.endswith('"') or "\\" in path_col:
                reason = "路径含引号或反斜杠转义（须为原生 UTF-8 相对路径）"
            elif sha_col != "DELETED" and not sha40_re.match(sha_col):
                reason = f"第 2 列必须为 DELETED 或 40 位十六进制 blob SHA（实得 `{sha_col}`）"
            elif verdict_col not in VALID_VERDICTS:
                reason = f"非法 verdict `{verdict_col}`"
            elif verdict_col == "deferred" and (len(parts) < 4 or not parts[3].strip()):
                reason = "verdict=deferred 缺少非空 note"
            if reason:
                bad_rows += 1
                if bad_rows <= 8:
                    rep.err(sec, f"文件级台账.tsv 第 {lineno} 行非法（{reason}）: {line[:120]}")
        if bad_rows > 8:
            rep.err(sec, f"文件级台账.tsv 共发现 {bad_rows} 行非法记录")
        if tracked_cnt > 0:
            rep.warn(
                sec,
                f"文件级台账.tsv 仍含 {tracked_cnt} 条未闭环 tracked 占坑行（tracked 不得作为终态遗留，请评估改判后再收口）",
            )
        if data_row_cnt > 1500:
            rep.warn(sec, f"文件级台账.tsv 当前 {data_row_cnt} 行（>1500），推进清零水位后请运行 `python scripts/sync_upstream_audit.py compact --at <水位>` 压缩")


def check_root_docs_and_gitignore(rep: Reporter) -> None:
    sec = "root-docs"
    docs_dir = ROOT / "docs"
    if not docs_dir.is_dir():
        rep.err(sec, "缺失外层 docs/ 目录")
        return

    for entry in sorted(docs_dir.iterdir()):
        if entry.is_dir() and entry.name not in ALLOWED_ROOT_DOC_DIRS:
            rep.err(sec, f"外层 docs/ 存在未授权并列顶层目录: docs/{entry.name}/")

    # Duplicate prefix check in 04.specs and 05.manuals
    for sub in ("04.specs", "05.manuals"):
        sub_dir = docs_dir / sub
        if not sub_dir.is_dir():
            continue
        by_num: dict[str, list[str]] = defaultdict(list)
        for f in sorted(sub_dir.iterdir()):
            if not f.is_file() or f.name == ".gitkeep":
                continue
            m = re.match(r"^(\d+)\.", f.name)
            if not m:
                rep.warn(sec, f"docs/{sub}/{f.name} 未按 `NN.topic.md` 编号命名")
                continue
            by_num[m.group(1)].append(f.name)
        for num, files in sorted(by_num.items()):
            if len(files) > 1:
                rep.err(sec, f"docs/{sub}/ 存在重号 {num}: {', '.join(files)}")

    # Root .gitignore must ignore nested repos and unified scratch root
    gitignore = ROOT / ".gitignore"
    if gitignore.is_file():
        lines = {l.strip() for l in read_text(gitignore).splitlines() if l.strip() and not l.strip().startswith("#")}
        for must_ignore in ("/kuaigeyun-mes/", "/kuaigeyun-aoci/", "/kuaigeyun-dist/", "/.tmp/"):
            if must_ignore not in lines:
                rep.err(sec, f"外层 .gitignore 缺少必需条目: {must_ignore}")

    cursorignore = ROOT / ".cursorignore"
    if cursorignore.is_file():
        clines = {l.strip() for l in read_text(cursorignore).splitlines() if l.strip() and not l.strip().startswith("#")}
        if ".tmp/" not in clines and "/.tmp/" not in clines:
            rep.err(sec, "外层 .cursorignore 缺少 `.tmp/` 排除项（避免索引会话临时草稿）")
    else:
        rep.err(sec, "缺失外层 .cursorignore")


def check_clutter(rep: Reporter) -> None:
    sec = "clutter"
    if (KM / ".windsurf" / "skills").exists():
        rep.err(sec, "主仓仍存在与 .agents/skills/ 重复的 .windsurf/skills/ 目录")
    if not (KM / ".agents" / "skills").is_dir():
        rep.warn(sec, "主仓缺少 .agents/skills/ 目录")

    # Forbid scattered .sync* / .review* scratch directories in root or kuaigeyun-mes
    scratch_pattern = re.compile(r"^\.(sync|review)", re.IGNORECASE)
    for entry in sorted(ROOT.iterdir()):
        if entry.is_dir() and scratch_pattern.match(entry.name):
            rep.err(sec, f"根仓存在未归口的散落临时目录: {entry.name}/（请统一放入 .tmp/ 并在收口后清理）")

    skip_dirs = {".git", "node_modules", ".venv", ".aoci", "dist", "src", "tests", "migrations", "__pycache__"}
    for entry in sorted(KM.iterdir()):
        if not entry.is_dir() or entry.name in skip_dirs:
            continue
        if scratch_pattern.match(entry.name):
            rep.err(sec, f"主仓存在散落临时目录: kuaigeyun-mes/{entry.name}/（临时草稿只允许放外层 .tmp/）")
            continue
        for sub in sorted(entry.iterdir()):
            if sub.is_dir() and scratch_pattern.match(sub.name):
                rel = sub.relative_to(ROOT).as_posix()
                rep.err(sec, f"主仓存在散落临时目录: {rel}/（临时草稿只允许放外层 .tmp/）")

    # Warn if unified .tmp/ still has leftover files
    tmp_dir = ROOT / ".tmp"
    if tmp_dir.is_dir() and any(tmp_dir.rglob("*")):
        rep.warn(sec, "外层 .tmp/ 非空：若当前会话/同步已收口，请及时清空")


def main() -> int:
    ap = argparse.ArgumentParser(description="跨仓约束与文档治理一致性校验")
    ap.add_argument(
        "--sync-rules-index",
        action="store_true",
        help="根据 .cursor/rules/*.mdc 与 .agents/skills/*/SKILL.md 重新生成 docs/00.rules-index.md",
    )
    args = ap.parse_args()

    if args.sync_rules_index:
        out_path = ROOT / "docs" / "00.rules-index.md"
        out_path.write_text(render_rules_index(), encoding="utf-8", newline="\n")
        print(f"Synced {out_path.relative_to(ROOT).as_posix()}")

    rep = Reporter()
    check_entrypoints(rep)
    check_cursor_rules(rep)
    check_upstream_sync_ssot(rep)
    check_root_docs_and_gitignore(rep)
    check_clutter(rep)

    for w in rep.warnings:
        print(w)
    for e in rep.errors:
        print(e)

    if rep.errors:
        print(f"\nGovernance check FAILED: {len(rep.errors)} error(s), {len(rep.warnings)} warning(s).")
        return 1

    print(f"Governance check PASSED: 0 errors, {len(rep.warnings)} warning(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
