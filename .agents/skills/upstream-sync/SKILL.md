---
name: upstream-sync
description: >-
  kuaigeyun-mes 私有 fork 上游同步唯一作业流程（SOP/台账/TSV/PRO 雷达）：fetch gitee/develop →
  sync_upstream_audit.py audit 出 NEW/REEVAL/DELETED/TRACKED 唯一待办 → 绿黄红三区评估 →
  cherry-pick / 手术摘取 / 异位移植 ported / PRO 私仓六源逆向复刻 → 分层验证 →
  verdict 落账 → 需评估 0 且无残留 tracked 才推水位 + compact + 双仓原子提交。
  Use when 上游同步 / 同步上游 / 拉取 gitee develop / 摘取或复刻上游提交 /
  推进清零水位 / sync_upstream_audit.py / pro_reverse_radar.py /
  维护 docs/06.upstream-sync 台账.md 或 文件级台账.tsv.
disable-model-invocation: false
---

# 上游同步（kuaigeyun-mes 私有 fork）

权威细则在 [docs/06.upstream-sync/SOP.md](../../../docs/06.upstream-sync/SOP.md)（分区处置、大规模冲突方法论、PRO 复刻、六源证据），现行水位与逐批决策在 [台账.md](../../../docs/06.upstream-sync/台账.md) + [文件级台账.tsv](../../../docs/06.upstream-sync/文件级台账.tsv)。**动手前必读 SOP.md 全文与台账当前水位块**（AGENTS.md 硬要求）；本 Skill 只锁固定流程、场景分流与硬禁速查，不替代 SOP。判定口径/红线要改先改 SOP，本 Skill 与之对齐，不做第二事实源。

## 硬禁（零容忍）

| 禁 | 含义 |
|----|------|
| **绕过 audit 待办** | 每轮唯一入口是 `audit --from <上轮清零水位> --to gitee/develop` 的 NEW/REEVAL/DELETED/TRACKED；禁止按 TSV 存量行逐行扫（看不见新增文件与 applied 文件的二次变更） |
| **手刷 sha_at_eval** | sha 只能由 audit/record 重建；NEW 差集非空先登记再判定，防新路径永久漏评 |
| **未清零推水位 / 留 tracked** | 仅当 `需评估 0`（含 `TRACKED=0`，脚本已将 `tracked` 计入需评估）时才推进台账水位并 `compact`；实跑 `compact` 遇 `tracked > 0` 或 `台账.md` 水位与 `--at` 不一致会直接拒绝写盘（exit 2）；区间内不插队跳摘 |
| **局部摘取记 applied** | 局部手术必须 `deferred --note <剩余项>`；仅相对 tip 全部 diff 处置完才记 applied；更新已有 `deferred` 时须显式刷新 `--note` |
| **TSV 写错口径** | 第 1 列只录**上游仓库路径**（禁止写本地异位落点如 `apps/kuaicaiwu/...`）；第 2 列只写 40 位 blob SHA 或 `DELETED`（禁止短 commit hash） |
| **domain-out 误标** | 仅限客户专属或不维护域（自动 `rule-out` 唯一真源见脚本 `AUTO_DOMAIN_OUT_*` 常量，其余客户域须人工判定）；通用 `core/`、`infra/`、异位移植财务路径严禁混标 |
| **merge-file 盲合 / 冲突未验强推** | `git merge-file` 用前必验 base（`theirs==base` 会静默丢上游增量）；历史 `deferred` 再入 scope 必对 `gitee/develop` tip **全量比对**；冲突密集批次（单文件 ≥5 冲突块或多文件服务层冲突）在 `pyflakes` + 上游测试通过前**禁止推送 origin**（SOP §4.5） |
| **迁移续连续号** | 上游迁移落地统一重映射 **14 位时间戳**首段且大于 `migrations/models/` 已有最大时间戳；已在库 `aerich` 记录过的文件名永不改 |
| **对照仓越界** | `kuaigeyun-aoci/`、`kuaigeyun-dist/` 只读评估：禁止 cherry-pick 进 `kuaigeyun-mes/`、禁止覆盖本地 `.aoci/`、禁止用上游 dist 替代本机构建；`riveredge-frontend/dist/` 不入库 |
| **批量 codemod / 五禁** | 禁脚本批量摘取、禁补丁/兼容/映射/兜底/猜测（`.cursor/rules/no-batch-codemod.mdc`、`no-fallback-patches.mdc`）；整取/移植必须保留本地硬化 |
| **临时产物乱落** | 预审 diff 包、三方合并中间文件、一次性脚本只落外层 `.tmp/`；禁止散建 `.sync*`/`.review*`，禁止把一次性脚本提交进 `scripts/` |
| **假清零提交序 / 越权推送** | 禁止先提交根仓台账再改/回滚主仓代码；禁止先 `compact` 再忘推 `台账.md` 水位；远端推送仅在用户明确要求时执行 |

## 每轮固定流程

```
0. 拉取    git -C kuaigeyun-mes fetch gitee develop --filter=blob:none
           git -C kuaigeyun-aoci pull --ff-only
           git -C kuaigeyun-dist pull --ff-only
           （可选雷达）python scripts/pro_reverse_radar.py --from <上轮水位> --to gitee/develop --aoci-from <上轮aoci提交> --aoci-to HEAD
           （可选规则对照）比对 kuaigeyun-aoci/.cursor/{rules,skills}/ 与根仓 .cursor/rules/、.agents/skills/，按需吸收（SOP §1）
1. 待办    python scripts/sync_upstream_audit.py audit --from <上轮清零水位> --to gitee/develop
           → NEW（先 record tracked 登记）/ REEVAL（逐个重判，历史 deferred 按 tip 全量比对）/ DELETED（核对本地去留）/ TRACKED（待改判占坑，计入需评估）/ SKIP 沿用
2. 评估    逐文件三区判定（下表）；大批量只读比对可派只读子代理并行预审，主线程统一写操作（SOP §4.3）；复杂/多路径 → 交用户决策（AGENTS.md）
3. 摘取    优先 cherry-pick -x；冲突按「保留本地功能 + 并入上游增量」解决（大冲突先按函数归属降维，见 SOP §4.5）；
           不能直接摘 → 按上游契约异位移植（财务唯一落点 apps/kuaicaiwu）或六源逆向复刻
4. 落账    python scripts/sync_upstream_audit.py record --to gitee/develop --verdict <v> [--note "..."] <path>...
5. 验证    每批：py_compile / esbuild transpile / 合并批次 pyflakes + 尽早跑上游新增或变更测试 / 聚焦 pytest / 触及文件 tsc / 契约扫描
6. 收口    见「收口协议」（双仓原子顺序，防假清零）
```

拉取注记：
- `kuaigeyun-mes` 始终 `--filter=blob:none`；上游 force-push 报 non-fast-forward 时用 `git -C kuaigeyun-mes update-ref refs/remotes/gitee/develop FETCH_HEAD` 对齐；`upstream` GitHub 镜像为重写链**勿用**，源码权威只认 `gitee/develop`。
- 只读对照仓 `kuaigeyun-dist` 若因上游 history squash 报 `pull --ff-only` 失败，可用 `git -C kuaigeyun-dist fetch origin develop` 后 `git -C kuaigeyun-dist reset --hard origin/develop` 对齐（仅限只读对照仓，严禁对 `kuaigeyun-mes` 使用）。

## audit 五桶 → 处置

| 桶 | 含义 | 处置 |
|----|------|------|
| NEW | TSV 无行的上游路径 | 先 `record --verdict tracked` 登记占坑，评估后改判终态 verdict |
| REEVAL | TSV 有行但 tip blob sha 已变 | 常规文件看 `git -C kuaigeyun-mes diff <from> <to> -- <path>` 增量重判；**历史 `deferred` 文件再入 scope 必对 `gitee/develop` tip 全量比对**（SOP §4.5）；原 verdict 不自动沿用 |
| DELETED | `--to` 侧该路径已删除/不存在且 TSV 尚未记 `DELETED` | 核对本地是否同源删除或刻意保留（如死页面副本）；对应 `record` 记 `DELETED` 行 verdict |
| TRACKED | 已用 `tracked` 占坑但尚未改判终态的行（**计入 `需评估`**） | 逐一完成评估并 `record` 改判终态；不归零前 `audit` 不会显示 `需评估 0` 且 `compact` 会拒绝写盘 |
| SKIP | sha 未变沿用既有终态判定 / `rule-out` 命中确定性域外规则 | 不复评；若 stderr WARN 提示 SKIP 含 `deferred`，核对本轮是否收口或显式刷新 `--note` 延留 |

## verdict 判定口径（record 前自检）

| verdict | 何时用 | 禁 |
|---------|--------|----|
| `applied` | 相对 tip 的**全部** diff 均已摘取/适配落地 | 局部摘取、漏摘尾巴 |
| `ported` | 跨架构异位移植：上游 `kuaizhizao/finance/**`、`finance-management/**`、`financeListCore.ts` 等 → 本地 `apps/kuaicaiwu/**`；迁移重编号 | 同一命名空间直抄也用 ported |
| `superset` | 本地已是超集，或经用户决策**永久保持本仓口径**的通用文件（`spoke-wheel` 免费口径、单文件 `orm_models` 注册表、非 `zh-CN` 五语 locale 等） | 把「没细看」当超集 |
| `deferred` | 缓置/局部摘取未完/待用户拍板 | `--note` 必填剩余项（空 note 会被脚本拒绝；更新已有 `deferred` 务必显式传新 `--note`，避免沿用过期旧 note） |
| `domain-out` | 真域外：客户专属或不维护域（如 `chenao`/`lianzhi`/`haier_iot` 及其他非自动跳过域外文件） | 通用 `core/`、`infra/`、财务移植路径误标（脚本会 WARN） |
| `tracked` | 仅 NEW 占坑登记 | **严禁作为终态遗留或带入 `compact`/推水位** |

确定性域外前缀由脚本自动 `SKIP[rule-out]`，无需逐文件入册（唯一真源为 [scripts/sync_upstream_audit.py](../../../scripts/sync_upstream_audit.py) 的 `AUTO_DOMAIN_OUT_*` 常量，当前含 `fast-deploy/`、`haoligo`/`haolisales`/`funide_oa`、`platformUpdateLogDedicated.ts`；注意点见 [reference.md](reference.md) §2）。

## 场景分流矩阵

| 场景 | 识别信号 | 处置 | verdict |
|------|----------|------|---------|
| 绿区纯增量/常规冲突 | 新文件、`updateLog`/`zh-CN` 文案类 | `cherry-pick -x` 或整取，验证后落地 | `applied` |
| 实质冲突/依赖本地偏离 | diff 与本地硬化交叉（`with_tenant`/`review_submitted`/权限门控/品牌） | 手术摘取：逐 hunk 并入上游增量、保留本地硬化；摘不完则局部先落并记 `deferred --note <剩余项>` | `applied` / `deferred --note` |
| 财务域异位 | `apps/kuaizhizao/finance/`、`pages/finance-management/`、`services/finance/`、`types/finance/`、`financeListCore.ts` 等 | 移植至 `apps/kuaicaiwu` 权威命名空间，改 import/API 前缀/前端路由 | `ported` |
| 上游迁移 | `migrations/models/NNN_*.py` | 重映射 14 位时间戳新文件落地；DDL 语义照上游 | `ported` |
| 本地超集/有意分叉 | 复核 diff 后本地覆盖上游、决策保留本仓口径、或非 `zh-CN` 五语 locale | 不摘，note 写明依据（复核法见 [reference.md](reference.md) §5） | `superset` |
| 客户专属域 | 命中 `AUTO_DOMAIN_OUT_*` 的定制目录/部署脚本，或 `chenao`/`lianzhi`/`haier_iot` 等客户专属文件 | 不摘；命中 `AUTO_DOMAIN_OUT_*` 不入册，其余人工登记 | `SKIP[rule-out]` / `domain-out` |
| PRO 私仓不可见 | 9 PRO + 5 行业包（上游源码迁私仓，信号只剩迁移/测试/文案/AOCI/dist） | `pro_reverse_radar` 采集 → 六源证据交叉 → L1 用户确认后复刻；L2 列多选项交用户；L3 仅登 `docs/02.requirements/`（SOP §5） | `ported` / `applied` / `deferred` |
| 上游删除文件 | `DELETED` 桶 | 同源删除或记刻意保留原因 | `DELETED` 行 verdict |
| 红区 | 删/坏现有功能、与本地架构冲突、同功能双实现并立 | 默认不取；用户明确要求才进方案讨论 | `domain-out` / `deferred` |
| 黄区多路径 | 多种可行落地法（停发提醒、行为变更、语义分叉） | 一次给齐场景/选项/推荐交用户选定 | 决策后定 |

## 摘取纪律（整取 vs 手术）

1. **整取前必查本地独有行**：已提交态用 `git -C kuaigeyun-mes diff gitee/develop HEAD -- <path>`，未提交冲突态用 `git -C kuaigeyun-mes diff gitee/develop -- <path>`（均为 `-`=上游、`+`=本地，方向别反）；独有行是硬化的先把增量手术并入，禁止整取覆盖。
2. **本地硬化清单**（移植/整取时必须保留）：tenant `with_tenant` 隔离、`review_submitted` 两段式、`require_audit_before_print`、spec-141 幂等、权限门控/`viewer_id` capabilities 下发、品牌口径、`.order_by("id")` 定序、本地刻意精简的追踪字段。
3. **上游 `types.py` capabilities 新字段必填**：任何构造该模型的 policy/dispatcher 文件必须同步补字段，否则 pydantic `ValidationError`（历史踩坑）。
4. **前端整取后补查「用了但未 import」标识符**（esbuild 不查类型，构建能过但运行时 `ReferenceError`）。
5. **`zh-CN` / `updateLog` 摘取法**：只摘业务键与已摘域条目，跳过客户域键（`haierIot`/`haoligo`）与 `platformUpdateLogDedicated.ts`；检查重复键/孤儿 key；i18n 默认只动 `zh-CN`（其余 5 语按 `.cursor/rules/i18n-zh-cn-only.mdc` 不随摘，TSV 记 `superset`）。
6. **manifest 双端镜像**：后端 manifest 为唯一源，前端镜像差异用 `sync_frontend_manifests_from_backend.py` + `scan_manifest_frontend_parity.py --fail-on high` 归位。
7. **金蝶同步分流**：入站字段按 path 分流星空/苍穹（`kingdee-sync-path-branch`），禁止无条件套另一套字段。
8. **大冲突文件降维与三方合并纪律**：单文件 >10 冲突块先按函数归属分诊（HEAD==base 取 tip / tip==base 取 HEAD / 双边改才三方合并）；`git merge-file` 用前必验 `theirs!=base`；splice 回写后必查四损伤（缩进错乱、冲突标记残留、重复定义/kwargs、多行语句截断，详见 SOP §4.5 与 [reference.md](reference.md) §9）。

## 验证分层

- **每批**：`python -m py_compile` / 前端 `esbuild` 转译（环境噪声只看目标文件）/ 聚焦 `pytest -x -q` / 触及文件 `npx tsc --noEmit`（既有基线错误可忽略但要核对非本批新增）/ 契约扫描按域（后端 `riveredge-backend/scripts/`：`scan_timezone_contract.py`、`scan_permission_bypass.py`、`scan_manifest_frontend_parity.py`；前端 `riveredge-frontend/scripts/`：`scan_unitable_row_cache.py`、`scan_purchase_amount_contract.py`；全部带 `--fail-on high`，命令见 [reference.md](reference.md) §6）。
- **合并批次加验**（凡经三方合并/splice 的后端文件，细则 SOP §4.5/§6）：`uv run pyflakes`（或 `uv run ruff check --select F821,F811`）undefined-name 扫描须零新增（编译查不出运行期 `NameError`）；窗口内上游新增/变更测试**尽早跑**——它们是一等损伤检测器，失败按「真移植缺失 / 本地刻意硬化 / 测试环境差异」三分诊，适配口径见 [reference.md](reference.md) §8。
- **批收尾里程碑**：全量 `uv run pytest`（后端）+ `npm run build`（前端）一次；`riveredge-frontend/dist/` 不入库。
- **上游测试缺陷**：上游单测可能自带 fixture/mock 缺陷，按本地惯例补 `in_transaction` noop mock，不改其断言语义。

## 收口协议（防假清零，顺序固定）

1. 复跑 `python scripts/sync_upstream_audit.py audit --from <上轮水位> --to gitee/develop` → 确认 **`需评估 0`**（`NEW=REEVAL=DELETED=TRACKED=0`，且无区间外 `tracked` 告警；`deferred` 须确认均已刷新剩余项 `--note`）。
2. **主仓 `kuaigeyun-mes/`（`develop`）**：验证通过 → 若改了本仓 AOCI 托管对象且环境挂载 AOCI，按 `.cursor/rules/build-push-aoci.mdc` 维护并暂存正式资产 → 提交本批同步代码（`feat(upstream-sync): <簇名>` 风格参照 git log）。
3. **根仓（`main`）**：TSV 落账完成 → **先更新 `台账.md`**（「当前清零水位」推进为 `<本轮清零水位>` + 「近轮收口记录」最上方插本批，只留最近 5 轮，更早滚 `archive/台账-YYYY-MM.md`）→ **再执行** `python scripts/sync_upstream_audit.py compact --at <本轮清零水位> --dry-run` 核对无异常 WARN 后实跑 `compact --at <本轮清零水位>`（确保 `台账.md` 水位与 `compact --at` 同值同批提交）。
4. 清 `.tmp/` 对应草稿 → 若本轮改动了 `.cursor/rules/` 或 `.agents/skills/` 先跑 `python scripts/check_governance_consistency.py --sync-rules-index` → 跑 `python scripts/check_governance_consistency.py` 确认 0 error。
5. 提交根仓 `docs/06.upstream-sync/`（+ 本 Skill/规则/`docs/00.rules-index.md` 若有改动）。
6. **推送（仅在用户明确要求推送时执行）**：冲突密集批次须已过 `pyflakes` + 上游测试门禁（SOP §4.5）；按 `.cursor/rules/git-push-sop.mdc`（主仓 `origin develop`、根仓 `main`）与 `.cursor/rules/build-push-aoci.mdc` 分流执行；**严禁推 `gitee`/`upstream`**。

## 已知坑

- `git diff A B` 不含工作区改动；批量 `record` 后复查 TSV 第 3 列 verdict 合法；更新 `deferred` 行不传 `--note` 会静默沿用旧 note。
- `sha_at_eval` 是评估时刻 sha 非 tip；复核一律对 `gitee/develop` tip 比。
- 本地「少行」≠漏摘：tests `__init__.py` 包化、`zh-CN` 重复 updateLog key 已删、4 个死页面副本刻意保留等属有意分叉（清单见 [reference.md](reference.md) §4）。
- 迁移撞号/双迁移幂等无害时保留并 note 标注，不重命名已执行文件。
- `apps.kuaizhizao.print.designer_presets` 裸 import 报「未定义设计器布局」是环境问题非本批引入。
- 上游 OO 发料桥接等本地不存在对应架构时，不平行另建，记 `domain-out`/`deferred` 写明本地替代架构。
- 上游 `document_recognition.py` 类隐性依赖漏摘会导致运行期 `ImportError`——落地后做 import smoke。

细则一律回 SOP 对应章节（章节路由见 [reference.md](reference.md) §1）；本 Skill 附加速查：有意分叉清单、superset 复核方法、命令全集、批次记录要素、测试适配与杂交损伤排查 → [reference.md](reference.md)。
