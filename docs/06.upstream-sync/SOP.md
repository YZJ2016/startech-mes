# 上游同步操作规程（SOP · kuaigeyun-mes 私有 fork）

> **归属**：本文件承载 `kuaigeyun-mes/` 同步开源上游的完整操作细则；项目级总纲见 [../../AGENTS.md](../../AGENTS.md)，唯一现行台账见 [台账.md](台账.md) 与 [文件级台账.tsv](文件级台账.tsv)，历史阶段交接归档见 [archive/](archive/)。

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

1. **唯一待办入口**：每轮必须以 `audit --from <上轮清零水位> --to gitee/develop` 输出的 `NEW` / `REEVAL` / `DELETED` 为清单（`SKIP` 且 sha 未变沿用既有判定不复评）。**禁止直接按 TSV 存量行逐行扫**（TSV 只是去重缓存，看不见上游新增文件，也看不见已标 `applied` 文件的二次变更）。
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

---

## 5. 上游私仓 PRO 应用逆向推理与本地复刻规范

上游将 9 个应用划为 PRO，其中大部分源码位于上游私仓、在开源 `gitee/develop` 中不可见；本私有 Fork 实行单仓聚合，全部 9 个应用均在 `kuaigeyun-mes/` 本地维护：

| 应用编码 | 上游状态 | 本地定位与落点 | 同步策略 |
| --- | --- | --- | --- |
| `kuaireport` / `kuaiiot` / `kuaivision` / `kuaiai` | 上游私仓（开源仓不可见源码） | 本仓 **PRO（4 PRO）**：`kuaigeyun-mes/riveredge-{backend,frontend}/src/apps/<app>/` | 逆向推理上游增量，在本地对应应用复刻 |
| `kuaiplm` / `kuaipd` / `kuaioa` | 上游私仓（开源仓不可见源码） | 本仓 **免费基础（base）**：`kuaigeyun-mes/riveredge-{backend,frontend}/src/apps/<app>/` | 逆向推理上游增量，在本地对应应用复刻 |
| `kuaicaiwu` | 上游拆入 `kuaizhizao/finance` 及私仓 | 本仓 **免费基础（base）**：唯一权威 `apps/kuaicaiwu`（**禁止**引入平行 `kuaizhizao/finance`） | 结合上游 `kuaizhizao/finance` 与逆向证据，异位移植至 `kuaicaiwu`（TSV 记 `ported`） |
| `kuaiconnect` | 目前仍在开源主仓（尚未移入私仓） | 本仓 `apps/kuaiconnect` | 当前直接按源码同步；若上游后续移入私仓，自动转入同等逆向复刻流程 |

### 5.1 强制逆向推理证据链（六源交叉核验）

当某轮同步涉及上述闭源/私仓 PRO 应用时，**禁止因看不到源码就跳过或凭空猜测**，必须综合以下 6 类证据逆向还原上游更新了哪些功能与契约：

1. **测试代码**：上游主仓 `riveredge-backend/tests/` 及前端测试中的接口路径、参数签名、响应结构、状态流转与回归断言；
2. **数据库迁移脚本**：`riveredge-backend/migrations/models/` 中新增/修改的表、字段、约束、索引与回填 SQL（落地时统一重映射为本地 14 位时间戳）；
3. **AOCI 与 `kuaigeyun-aoci/`**：`kuaigeyun-aoci/` 中的 `aoci*.txt` 认知条目、`.cursor/memory/` 功能踩坑笔记、`.cursor/rules/` 与 `.cursor/skills/` 契约；
4. **已发布前端对照**：`kuaigeyun-dist/` 中的实际前端构建产物（核对路由、API 调用路径、页面交互与字段展示）；
5. **文案与更新日志**：上游 `zh-CN.ts` 新增/修改的 i18n key 与 `platformUpdateLog.ts` 更新日志条目（识别用户可见功能增量）；
6. **本地现有代码底座**：对照 `kuaigeyun-mes/riveredge-{backend,frontend}/src/apps/<app>/` 现有模型、服务、页面与本地硬化（租户 `with_tenant` 隔离、权限门控、事务语义、品牌口径）。

### 5.2 复刻与落账纪律

1. **先出推理清单再动手**：属黄区（PRO 源码缺失），须先列出「推理出的功能增量 + 对应证据来源（迁移/测试/AOCI/记忆/Skill/文案/dist）+ 影响面」，经用户确认后复刻；证据不足的细节必须显式标注交用户拍板，**严禁猜测补全**。
2. **只落本地真源、保留本地硬化**：复刻实现严格落在 `kuaigeyun-mes/` 对应应用真源（财务只落 `kuaicaiwu`），保留本地租户隔离、审核/权限门控与幂等契约，并补齐对应单测与前端校验。
3. **台账与 TSV 登记**：关联的上游迁移/测试/文案/平行财务路径按实际处置登记 `ported` 或 `applied`（局部未完必须记 `deferred --note <剩余项>`），并在 [台账.md](台账.md) 注明复刻依据与范围。

---

## 6. 分层验证与收口

1. **每批验证**：每批摘取后跑相关域验证（语法检查 + 相关 `pytest` + 触及文件 `tsc`/转译 + 契约扫描）。
2. **批收尾里程碑**：全量 `pytest` / `tsc` / `npm run build` 降为批收尾里程碑一次；`riveredge-frontend/dist/` 不入库，无需提交 dist。
3. **台账瘦身、归档与治理自检（保持长期有界）**：
   - 更新 [台账.md](台账.md)（当前清零水位表 + 本轮收口摘要，新批次插在最上方）；`台账.md` **只保留最近 5 轮记录**（≤ ~250 行），更早批次按月滚入 `archive/台账-YYYY-MM.md`；
   - 区间达到 `需评估 0` 并推进水位后，运行压缩命令保持 [文件级台账.tsv](文件级台账.tsv) 长期有界（自动清除已删死行、已落水位的 `applied` 断点与规则化纯域外路径，保留全部存活的 `deferred`/`superset`/`ported`/特例 `domain-out`）：
     ```bash
     python scripts/sync_upstream_audit.py compact --at <本轮清零水位>
     ```
   - 确定性纯域外前缀（`fast-deploy/`、`haoligo`/`haolisales`/`funide_oa` 专属目录与迁移、`platformUpdateLogDedicated.ts`）由 `sync_upstream_audit.py` 自动归入 `SKIP[rule-out]`，无需逐文件入册 TSV；
   - 若本轮产生阶段交接文档，收口后移入 [archive/](archive/) 并标 `status: archived`；
   - 运行 `python scripts/check_governance_consistency.py` 确认 0 error。
4. **双仓提交原子顺序（防假清零）**：
   - 因业务代码在 `kuaigeyun-mes/`（`develop`）、同步台账与 TSV 在根仓 `docs/06.upstream-sync/`（`main`），每轮收口必须按以下顺序提交：**① 验通并提交主仓 `kuaigeyun-mes/` 同步代码 → ② 落账 TSV、更新 `台账.md` 并按需执行 `compact` → ③ 清空 `.tmp/` 对应草稿并跑通 `check_governance_consistency.py` → ④ 紧接着提交根仓 `docs/06.upstream-sync/`**。严禁先提交根仓台账再修改或回滚主仓代码。
