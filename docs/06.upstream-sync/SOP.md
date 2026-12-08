# 上游同步操作规程（SOP · kuaigeyun-mes 私有 fork）

> **归属**：本文件承载 `kuaigeyun-mes/` 同步开源上游的完整操作细则；项目级总纲见 [../../AGENTS.md](../../AGENTS.md)，唯一现行台账见 [台账.md](台账.md) 与 [文件级台账.tsv](文件级台账.tsv)，历史阶段交接归档见 [archive/](archive/)。例行同步的执行入口、场景分流与硬禁速查见 Skill [.agents/skills/upstream-sync/](../../.agents/skills/upstream-sync/SKILL.md)。

---

## 1. 权威源与只读对照仓

- **源码权威**：`gitee` = `git@gitee.com:kuaigeyun/kuaigeyun.git` 的 `develop` 分支（拉取命令：`git -C kuaigeyun-mes fetch gitee develop --filter=blob:none`）。
- **只读对照仓**（外层工作区同级克隆，**不是第二套源码，不进入 `kuaigeyun-mes` 的 remote**）：

| 本地路径 | 上游 | 参考什么 |
| --- | --- | --- |
| `kuaigeyun-aoci/` | `git@gitee.com:kuaigeyun/kuaigeyun-aoci.git` | 上游 AOCI 治理索引、正式资产与 `.cursor/skills/`。对照上游认知意图；本地 fork 继续用自己的 `.aoci/` |
| `kuaigeyun-dist/` | `git@gitee.com:kuaigeyun/kuaigeyun-dist.git` | 上游已发布前端构建产物。对照上游界面与行为；本地继续自行构建，`riveredge-frontend/dist/` 不入库 |

- 两仓默认分支 `develop`，`origin` 只 fetch（push 为 `DISABLED`）。更新方式：

```bash
git -C kuaigeyun-aoci pull --ff-only
git -C kuaigeyun-dist pull --ff-only
```

- **对照仓禁令**：评估治理意图、主仓已不再跟踪的 `.aoci` 或上游前端行为时先查阅两仓，但**禁止**将其 cherry-pick 或合并进 `kuaigeyun-mes/`，**禁止**覆盖本地 `.aoci/`，**禁止**用上游 dist 代替本机构建或部署。
- **上游规则与 Skills 对照**：上游已将 `.cursor/rules/` 与 `.cursor/skills/` 迁至 `kuaigeyun-aoci/`；拉取 `kuaigeyun-aoci` 后可在根仓直接比对 `kuaigeyun-aoci/.cursor/rules/` ↔ 根仓 `.cursor/rules/` 与 `kuaigeyun-aoci/.cursor/skills/` ↔ 根仓 `.agents/skills/`（保持同名 1:1 映射），按需吸收通用代码契约与 Skill（`globs` 须补 `kuaigeyun-mes/` 前缀，剔除 RN 移动 Skill 与平行财务规则，环境类规则保持本地分叉），吸收后执行 `python scripts/check_governance_consistency.py --sync-rules-index` 刷新跨工具路由表。

---

## 2. 评估分区与决策红线

1. **先评估，后动手**：逐个上游提交/变更文件评估对本地功能的影响；**任何导致现有功能不可用、被删除或行为劣化的变更不得直接落地**。
2. **三区分类处置**：

| 分区 | 含义 | 处置 |
| --- | --- | --- |
| 绿区 | 可直接 cherry-pick 或仅常规冲突（updateLog/locale 类）；不影响现有功能 | 评估后可摘，验证后落地 |
| 黄区 | 有实质冲突、依赖本地偏离、上游代码在 pro 仓缺失、或含行为变更（如停发某提醒） | 逐案列影响面交用户决策，确认后适配或重建 |
| 红区 | 会删除/破坏现有功能、与本地架构冲突、或造成同功能双实现并立 | 默认不取；用户明确要求才进入方案讨论 |

3. **复杂情况与多路径交用户决策**：遵循 [../../AGENTS.md](../../AGENTS.md)「多选项必须交用户决策」，一次给齐场景、选项、推荐与理由，由用户选定后继续。

---

## 3. 文件级台账与防漏硬约束

工具：外层 [../../scripts/sync_upstream_audit.py](../../scripts/sync_upstream_audit.py)，维护 [文件级台账.tsv](文件级台账.tsv)（`upstream_path → sha_at_eval → verdict → note`）。命令均在外层根仓执行：

```bash
python scripts/sync_upstream_audit.py audit --from <上轮清零水位> --to gitee/develop
python scripts/sync_upstream_audit.py record --to <tip> --verdict <v> [--note "..."] <path>...
```

必须遵守以下 4 条防漏红线：

1. **唯一待办入口**：每轮必须以 `audit --from <上轮清零水位> --to gitee/develop` 输出的 `NEW` / `REEVAL` / `DELETED` / `TRACKED`（`tracked` 占坑行计入 `需评估`，不归 `SKIP`）为清单（`SKIP` 且 sha 未变沿用既有终态判定不复评）。**禁止直接按 TSV 存量行逐行扫**（TSV 只是去重缓存，看不见上游新增文件，也看不见已标 `applied` 文件的二次变更）。
2. **禁止手刷 `sha_at_eval`**：sha 刷新必须经 `audit` 重建文件清单；每轮第一步先跑 `NEW` 差集，输出非空即先登记再判定（避免上游新增路径在 TSV 无行而永久漏评）。
3. **清零才推水位、不插队跳摘**：仅当 `audit` 输出 `需评估 0` 时才推进 [台账.md](台账.md) 水位；未清零区间内不插队跳摘（紧急热摘不得提前把未完整比对文件的 TSV sha 推到更高 tip）。
4. **判定口径严守**：
   - **只录上游路径、只写 40 位 blob SHA**：TSV 第 1 列必须为上游仓库路径（禁止把本地异位落点如 `apps/kuaicaiwu/...` 写成 `upstream_path`）；第 2 列必须为 `DELETED` 或 40 位十六进制 blob SHA（禁止手写短 commit hash）。
   - **局部摘取禁记 `applied`**：仅当相对 `<tip>` 的全部 diff 均已明确处置才记 `applied`；局部手术摘取必须记 `deferred --note <剩余项>`，防止 `sha_at_eval` 锁死成 `SKIP` 盲区。
   - **`ported` / `superset` / `domain-out` 严格分离**：
     - **`ported`**：架构异位移植（如上游 `apps/kuaizhizao/finance/**` / `finance-management/**` 移植至本地 `apps/kuaicaiwu/**`，或迁移重编号）；历史存量中标为 `domain-out` 的上游财务路径在后续 `REEVAL` 触及时自然升级为 `ported`。
     - **`superset`**：本地已是超集或经用户决策永久保持本仓口径的通用文件（如 `core/` 下 `spoke-wheel` 免费口径分叉）。
     - **`domain-out`**：仅限客户专属或不维护域（如 `haoligo`/`chenao`/`lianzhi`/`fast-deploy`），**禁止**将通用 `core/`、`infra/` 文件随域误标 `domain-out`。

---

## 4. 落地顺序、迁移号与并行预审

1. **落地顺序**：优先 `git cherry-pick`；冲突按「保留本地功能 + 并入上游增量」解决。不能直接 cherry-pick（架构偏离、pro 侧缺口）时，分析上游实现思路后按其契约（迁移 DDL、前端调用、测试）在本地复刻，并保留本地硬化（租户隔离、事务语义、权限门控）。
2. **迁移号避让**：上游迁移不得直接续接连续序号；需要落地的迁移统一重映射为本地 **14 位时间戳**（须大于 `kuaigeyun-mes/riveredge-backend/migrations/models/` 已有最大时间戳），绝不修改已在库 `aerich` 表记录过的文件名。
3. **只读预审可并行**：文件级超集/适配判定属纯只读比对，可派只读子代理按文件包并行预审（要求逐文件给出 verdict + 证据行号），主线程统一做落地与写操作。
4. **临时工作区**：同步预审 diff 包、三方合并中间文件与一次性分析脚本一律只落外层 `.tmp/`（如 `.tmp/sync-review/`、`.tmp/merge/`），本轮收口后清空。
5. **大规模冲突解决方法论**（多冲突块文件逐函数三方合并时必守）：
   - **`git merge-file` 用前必验 base**：当上游增量在水位基点已存在时（theirs==base），三向合并会把本地缺失误判为「刻意删除」，**零冲突、零告警地丢弃上游内容**（R16 `_create_requisition_in_tx` 整组字段贯穿即此丢法）。用前必须核对 base 版本是否已含该增量；已含则函数级三方合并对该函数**无效**，改按 tip 全量比对手工手术。
   - **deferred 文件再入 scope 一律对上游 tip 全量比对**：历史 deferred 分叉文件的上游存量增量（水位前已落地、本地从未移植的部分）不在本轮窗口 diff 内，任何「仅窗口增量」的合并都会静默漏掉它们。
   - **splice 回写后必查四损伤**：① 类方法被降级为模块级函数（缩进错乱）；② 孤儿冲突标记残留；③ 重复 kwargs / 重复定义；④ 多行语句被截断（签名、调用、import 块中间被插入）。逐函数合并后必须 `ast.parse` + pyflakes 双验（见 §6）。
   - **推送门禁**：冲突密集批次（单文件 ≥5 冲突块或多文件服务层冲突）在 pyflakes undefined-name 扫描与上游相关测试通过前**不得推送 origin**；若用户要求中途推送保护现场，必须在交付说明中明确标注「仓储/对应路径未闭环、不可部署」。
   - **降维路径**：冲突块超 10 块的文件，先按函数归属分诊（HEAD==base 取 tip / tip==base 取 HEAD / 双边改才三方合并），模式分组批量裁决，禁止逐冲突块临场拍脑袋。

---

## 5. 上游私仓 PRO 应用逆向推理与本地复刻规范

上游将全部 9 个 PRO 应用（自 `63c99d66b0` / 2026-11-27 起，`kuaiconnect`、`kuaivision` 与 `kuaizhizao/finance/` 总账/税务/固资/成本段亦已正式迁出开源主仓，最后开源源码快照为 `9aa77dae29`）以及全部 5 个原免费行业包移入私仓；本私有 Fork 实行单仓聚合，全部 9 个应用与 5 个行业包均在 `kuaigeyun-mes/` 本地维护：

| 应用编码 | 上游状态 | 本地定位与落点 | 同步策略 |
| --- | --- | --- | --- |
| `kuaireport` / `kuaiiot` / `kuaivision` / `kuaiai` | 上游私仓（`kuaivision` 自 `63c99d66b0` 迁入私仓） | 本仓 **PRO（4 PRO）**：`kuaigeyun-mes/riveredge-{backend,frontend}/src/apps/<app>/` | `kuaiai`/`kuaireport`/`kuaiiot` 走本地自研主线并择优吸收高价值增量与缺陷修复；`kuaivision` 按六源逆向复刻 |
| `kuaiplm` / `kuaioa` / `kuaipd` | 上游私仓（`kuaipd` 上游本身为纯菜单接管壳，业务在 `kuaizhizao`） | 本仓 **免费基础（base）**：`kuaigeyun-mes/riveredge-{backend,frontend}/src/apps/<app>/` | `kuaiplm`/`kuaioa` 按六源逆向复刻；`kuaipd` 随宿主 `kuaizhizao` 交付/物流/售后常规同步 |
| `kuaicaiwu` | 上游拆为开源 `kuaizhizao/finance`（业财）+ 私仓 PRO（总账/税务/固资/成本，自 `63c99d66b0` 迁出） | 本仓 **免费基础（base）**：唯一权威 `apps/kuaicaiwu`（维持单应用不拆目录，后续内部做 `subledger/`+`gl/` 分层收敛） | 开源业财异位移植至 `kuaicaiwu`（TSV 记 `ported`），私仓总账/税务/固资/成本按六源证据复刻 |
| `kuaiconnect` | 自 `63c99d66b0` 迁入上游私仓（前端真源在 `pages/system/` 连接管理） | 本仓 **免费基础（base，不入 `PRO_APP_CODES`）**：后端 `apps/kuaiconnect` + 前端 `src/pages/system/{apis,application-connections,data-sources,datasets}` | 按六源逆向复刻后端连接器增量，前端仅同步 `pages/system/` 增量（禁止拉回过时死副本 `apps/kuaiconnect/pages/`） |
| 5 行业包（`ind_electronics` / `ind_relay` / `ind_mold` / `spoke_wheel` / `ind_foreign_trade`） | 上游全迁私仓并标 PRO（上游 `spoke-wheel` 改名 `ind-spoke-wheel`） | 本仓 **免费行业包**：`kuaigeyun-mes/riveredge-{backend,frontend}/src/apps/<pkg>/`（本地永久保留 `spoke-wheel` 免费口径） | 按实际交付价值与六源证据择优复刻 |

### 5.1 强制逆向推理证据链（六源交叉核验与自动化雷达）

每轮拉取 `gitee/develop` 与 `kuaigeyun-aoci` 后，可先运行外层只读雷达脚本自动采集私仓变更信号到 `.tmp/`：

```bash
python scripts/pro_reverse_radar.py --from <上轮水位> --to gitee/develop --aoci-from <上轮aoci提交> --aoci-to HEAD
```

当某轮同步涉及上述闭源/私仓 PRO 应用时，**禁止因看不到源码就跳过或凭空猜测**，必须综合以下 6 类证据及开源主仓中的 **`optional_pro` / `import_pro_*` / `pro_app_available` 跨应用隐性调用契约** 逆向还原上游更新了哪些功能与契约：

1. **测试代码**：上游主仓 `riveredge-backend/tests/` 及前端测试中的接口路径、参数签名、响应结构、状态流转与回归断言；
2. **数据库迁移脚本**：`riveredge-backend/migrations/models/` 中新增/修改的表、字段、约束、索引与回填 SQL（落地时统一重映射为本地 14 位时间戳）；
3. **AOCI 与 `kuaigeyun-aoci/`**：`kuaigeyun-aoci/` 中的 `aoci*.txt` 认知条目、`.cursor/memory/` 功能踩坑笔记、`.cursor/rules/` 与 `.cursor/skills/` 契约；
4. **已发布前端对照**：`kuaigeyun-dist/` 中的实际前端构建产物——**仅允许只读核对路由、API 调用路径、页面交互、枚举与字段展示；严禁对压缩 JS 做格式化反编译拷贝入源码，严禁以 dist 产物作为“上游一定存在某后端逻辑”的孤证（必须与迁移/单测/AOCI 交叉印证）**；
5. **文案与更新日志**：上游 `zh-CN.ts` 新增/修改的 i18n key 与 `platformUpdateLog.ts` 更新日志条目（识别用户可见功能增量）；
6. **本地现有代码底座**：对照 `kuaigeyun-mes/riveredge-{backend,frontend}/src/apps/<app>/` 现有模型、服务、页面与本地硬化（租户 `with_tenant` 隔离、权限门控、事务语义、品牌口径）。

### 5.2 复刻与落账纪律

1. **L1 / L2 / L3 可复刻性分级与先清单后动手**：
   - **L1（高置信）**：有迁移 DDL + 后端单测（或源码快照/AOCI 精确根因文档）+ 本地有对应基线 → 输出「推理清单 + 影响面」，经用户确认后复刻实现并补齐单测；
   - **L2（中置信）**：仅有文案/更新日志 + 部分迁移或 AOCI 摘要、缺少完整接口或算法断言 → **严禁猜测补全**（遵循 `no-fallback-patches`），将不确定细节列为多选项交用户拍板后再实现；
   - **L3（低置信 / 本地自研轨已覆盖）**：仅更新日志一笔带过或目标应用已走本地自研超集轨 → 仅登记为需求参考入 `docs/02.requirements/`，不强行逆向复刻。
2. **只落本地真源、保留本地硬化**：复刻实现严格落在 `kuaigeyun-mes/` 对应应用真源（财务只落 `kuaicaiwu`），保留本地租户隔离、审核/权限门控与幂等契约，并补齐对应单测与前端校验。
3. **台账与 TSV 登记**：关联的上游迁移/测试/文案/平行财务路径按实际处置登记 `ported` 或 `applied`（局部未完必须记 `deferred --note <剩余项>`），并在 [台账.md](台账.md) 注明复刻依据与范围。

---

## 6. 分层验证与收口

1. **每批验证**：每批摘取后跑相关域验证（语法检查 + 相关 `pytest` + 触及文件 `tsc`/转译 + 契约扫描）。
   - **pyflakes undefined-name 扫描为冲突批次必跑门禁**：`ast.parse`/`py_compile` 通过不代表无损伤——行持久化丢失、循环头变量缺失、模块常量被吞都是**编译查不出的运行期 NameError**（R16 单次扫描出 40+ 处）。凡经三方合并/splice 的后端文件，收口前必须跑 pyflakes 确认 undefined-name 相比合并基线为零新增。已知误报勿动：星号 import 的 re-export shim 文件（`unable to detect undefined names`）、引号类型注解（如 `"User"` 仅出现于注解）。
   - **上游新增/变更测试是一等损伤检测器，尽早跑**：窗口内上游带来的测试覆盖的是上游自己验证过的行为契约，本地跑它们能暴露 compile/tsc 永远查不出的语义缺失（R16：22失败/253通过一次性暴露全部移植缺口）。应在冲突解决后**第一时间**跑，而不是收尾时才跑；失败按「真移植缺失 vs 本地刻意硬化 vs 测试环境差异」三分诊（适配口径见 reference.md 测试适配 taxonomy）。
2. **批收尾里程碑**：全量 `pytest` / `tsc` / `npm run build` 降为批收尾里程碑一次；`riveredge-frontend/dist/` 不入库，无需提交 dist。
3. **台账瘦身、归档与治理自检（保持长期有界）**：
   - 更新 [台账.md](台账.md)（当前清零水位表 + 本轮收口摘要，新批次插在最上方）；`台账.md` **只保留最近 5 轮记录**（≤ ~250 行），更早批次按月滚入 `archive/台账-YYYY-MM.md`；
   - 区间达到 `需评估 0`（含 `tracked=0`）并先将新水位写入 `台账.md` 后，运行压缩命令保持 [文件级台账.tsv](文件级台账.tsv) 长期有界（自动清除已删死行、已落水位的 `applied` 断点与规则化纯域外路径，保留全部存活的 `deferred`/`superset`/`ported`/特例 `domain-out`；若仍残留 `tracked` 或 `台账.md` 水位未对齐，实跑直接拒绝写盘）：
     ```bash
     python scripts/sync_upstream_audit.py compact --at <本轮清零水位>
     ```
   - 确定性纯域外前缀（`fast-deploy/`、`haoligo`/`haolisales`/`funide_oa` 专属目录与迁移、`platformUpdateLogDedicated.ts`）由 `sync_upstream_audit.py` 自动归入 `SKIP[rule-out]`，无需逐文件入册 TSV；
   - 若本轮产生阶段交接文档，收口后移入 [archive/](archive/) 并标 `status: archived`；
   - 运行 `python scripts/check_governance_consistency.py` 确认 0 error。
4. **双仓提交原子顺序（防假清零）**：
   - 因业务代码在 `kuaigeyun-mes/`（`develop`）、同步台账与 TSV 在根仓 `docs/06.upstream-sync/`（`main`），每轮收口必须按以下顺序提交：**① 验通并提交主仓 `kuaigeyun-mes/` 同步代码 → ② 落账 TSV、更新 `台账.md` 并按需执行 `compact` → ③ 清空 `.tmp/` 对应草稿并跑通 `check_governance_consistency.py` → ④ 紧接着提交根仓 `docs/06.upstream-sync/`**。严禁先提交根仓台账再修改或回滚主仓代码。
