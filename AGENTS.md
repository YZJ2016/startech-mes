# AGENTS.md

改代码或配置前先读本文件。**整个项目必须从本根仓打开，禁止直接以 `kuaigeyun-mes/` 等子仓作为工作区打开**。外层根仓（本文所在 Git，`main`）统一管理项目约束、`.cursor/rules/*.mdc`（业务契约规则，按 `kuaigeyun-mes/...` 路径触发）、`.agents/skills/`（开放标准业务 Skills，Cursor / Antigravity / Codex 原生发现）、工程文档与上游同步台账/脚本；长期开发的业务主仓是独立 Git 仓库 `kuaigeyun-mes/`（父仓 `.gitignore` 排除，禁止把子仓文件提交进父仓）。细则以对应设计/缺口/规则为准，不要在本文件展开决策表。

> **多工具兼容协议（Cursor / Antigravity / Codex / Devin）**：Cursor 会原生按 `globs` 自动加载 `.cursor/rules/*.mdc`；使用 **Antigravity / Codex / Devin** 修改 `kuaigeyun-mes/` 代码前，须先查阅自动生成的规则路由表 [docs/00.rules-index.md](docs/00.rules-index.md)，按目标改动目录读取命中的 `.cursor/rules/*.mdc` 原文后再动手。

## 红线

1. 不改既有接口契约（URL、method、认证头、响应外层结构）。
2. 业务实现与提交只落 `kuaigeyun-mes/`。沿用该仓现栈：Python 3.11、FastAPI、Pydantic、Tortoise ORM、aerich、PostgreSQL、Taskiq；PC 端 `riveredge-frontend/`（React 18、TypeScript、Vite、Ant Design）。不引入第二套 ORM、认证或前端框架。换栈或大版本升级必须单独立项。
3. 改模型、枚举、接口或库字段前，核对 `riveredge-frontend` 调用方与 aerich 迁移。租户 / 组织隔离沿用快格现有实现。
4. 未实际跑通命令，不得声称测试/构建成功。
5. 外层 `docs/` 按编号分层；开发单元从 `docs/01.temlplates/01.development_unit_template.md` 复制到 `docs/04.specs/`。不要新建并列顶层目录，不要纠正 `01.temlplates` 拼写。
6. 可调业务配置沿用快格现有配置方式。密钥仍禁止进仓库，也禁止明文进可被运营编辑的配置。

## 多选项必须交用户决策

写需求、设计、拆分 spec，以及落地或修复代码时，只要存在多个可行的落地选项或修复选项，停下来由用户选定后再继续。不得用行业惯例、框架常见写法或「一般如此」自行拍板。

向用户说明时一次给齐：

1. **场景**：要解决的问题，以及它在当前仓库里的实际落点（文件、符号、调用关系）。
2. **选项**：每个做法改什么、影响哪一端。
3. **推荐**：只推一项，并写理由。取舍按本项目长期演进（现栈能否延续、契约与隔离是否保持、以后改动的成本），不按这次少改几行。

系统实际怎么工作，只以已经读到的代码为准。没在代码里出现的行为、字段、接口或调用方，不得写成既成事实，也不得用来制造或排除选项。代码与文档不一致时，指出冲突处，以代码为准。由代码唯一确定、不存在第二种做法时，直接做，不必再请示。

## 仓库

| 路径 | 角色 |
| --- | --- |
| `kuaigeyun-mes/riveredge-backend/` | 长期开发的后端（FastAPI）。新后端改这里。 |
| `kuaigeyun-mes/riveredge-frontend/` | 长期开发的 PC Web。新界面默认改这里。 |
| `kuaigeyun-mes/kuaigeyun-client/riveredge-app-mobile/` | 移动端 uni-app x 工程（H5、小程序、Android、iOS）；业务调用现有后端。 |
| `kuaigeyun-mes/kuaigeyun-client/riveredge-app-station/` | 工位端 Electron 壳；业务页面仍在 `riveredge-frontend/`。 |
| `kuaigeyun-mes/fast-deploy/` | 部署脚本。除非任务点名，不改。 |

改 MES 时 Git 根必须是 `kuaigeyun-mes/`。`kuaigeyun-client/` 由该仓跟踪，不另建 Git；该仓的提交只在该子仓内进行。

外层仓库**只保留 `main`**。文档与本文件只在 `main` 上改，不要在外层开长期功能分支。业务主仓 `kuaigeyun-mes/` 不受此约束。

改 `kuaigeyun-mes/riveredge-backend` 的 aerich 迁移时：文件仍放 `migrations/models/`；排序键是文件名第一个 `_` 之前的整数，不是中间时间戳。**禁止**接开源仓现有最大序号（如 793、794）续编——用户私有仓可能占用同一段连续序号。新迁移第一段须为 14 位时间戳，且大于本目录已有迁移文件名里出现过的最大时间戳（例：`20260924130000_kuaiai_chat_tables.py`）。不要另起 `001_` 重编；本仓只有一个 Tortoise app `models`，不能靠新目录得到第二套序号。已在库 `aerich` 表记录过的文件名不要改；未执行过的才可以改名。

## 上游同步（kuaigeyun-mes 私有 fork）

执行上游同步前**必先完整阅读** [docs/06.upstream-sync/SOP.md](docs/06.upstream-sync/SOP.md)（分区处置、落地顺序、TSV 防漏硬约束、迁移避让、并行预审与分层验证均收口于该手册，不在本文件展开）。

- **源与对照仓**：源码权威为 `gitee/develop`（`git@gitee.com:kuaigeyun/kuaigeyun.git`）；外层只读克隆 `kuaigeyun-aoci/`、`kuaigeyun-dist/`（`develop`，push `DISABLED`）仅作评估参考，禁止合入 `kuaigeyun-mes/`、禁止覆盖本地 `.aoci/`、禁止替代本机构建（`riveredge-frontend/dist/` 不入库）。
- **唯一真源与脚本**：现行水位与台账统一维护在外层 `docs/06.upstream-sync/台账.md` 与 `docs/06.upstream-sync/文件级台账.tsv`（历史归档见 `archive/`），审计脚本统一放外层 `scripts/sync_upstream_audit.py`；主仓不再维护并行同步目录或脚本。
- **核心红线**：先评估后动手，不得删除/破坏/劣化现有功能；每轮必须以 `python scripts/sync_upstream_audit.py audit` 输出的 `NEW`/`REEVAL`/`DELETED` 为唯一待办入口，`需评估 0` 才推进水位；局部摘取禁记 `applied`、异位移植记 `ported`。
- **上游私仓 PRO 逆向复刻**：上游 9 个 PRO 应用（自 `63c99d66b0` 起已全部迁入上游私仓；本地定位：4 PRO `kuaireport`/`kuaiiot`/`kuaivision`/`kuaiai` + 5 免费 base `kuaiplm`/`kuaipd`/`kuaioa`/`kuaicaiwu`/`kuaiconnect`）及 5 个行业包，凡上游在私仓不可见源码的更新，须综合测试代码、迁移脚本、`kuaigeyun-aoci/`（AOCI/记忆/Skill）、`kuaigeyun-dist/`、文案/更新日志及本地代码逆向推理功能增量并在本地复刻（财务唯一落点 `kuaicaiwu`）；细则与六源证据链见 [docs/06.upstream-sync/SOP.md](docs/06.upstream-sync/SOP.md) §5。

## 文档

跨仓文档与约束导航见 [docs/00.doc-map.md](docs/00.doc-map.md)。外层 `docs/` 只按现有编号目录写，不新建并列顶层目录，不纠正 `01.temlplates` 拼写。各层不得串写：

| 目录 / 文件 | 用途 | 不能写什么 |
| --- | --- | --- |
| `docs/00.doc-map.md` | 跨仓约束与文档总索引（连接外层、主仓与对照仓） | 不写长篇正文或流水台账 |
| `docs/00.rules-index.md` | 跨工具规则与 Skills 自动路由表（供 Antigravity / Codex / Devin 检索 `.cursor/rules/*.mdc` 与 `.agents/skills/`） | 禁止手改；增删改规则或 Skill 后由 `check_governance_consistency.py --sync-rules-index` 生成 |
| `docs/01.temlplates/` | 模板 | 不在模板里填某个需求的正文 |
| `docs/02.requirements/` | 需求与缺口清单 | 不写实现步骤、验证记录 |
| `docs/03.design/` | 调研与设计 | 不写可执行 task 清单 |
| `docs/04.specs/` | 实现单元（spec / plan / task）**唯一**落点 | 不写到 `docs/superpowers/` 或其他技能默认路径 |
| `docs/05.manuals/` | 运维与验证手册 | 不写实现计划 |
| `docs/06.upstream-sync/` | 上游同步规程与唯一现行真源（`SOP.md`、`台账.md`、`文件级台账.tsv`、`archive/`） | 不在主仓或外层其他目录另建同步总账 |

新 spec 从模板复制五章，文件名 `NN.kebab-case-topic.md`。开写前看 `docs/04.specs/` 目录，序号接该目录已有最大 `NN`（两位）。**同一序号只许一个文件**（禁止 `74.foo.md` 与 `74.bar.md` 并存）。`docs/05.manuals/` 同样按目录最大号顺延，禁止同号。spec 开放缺口须能追溯到 `02.requirements/`，不要只散落在各 spec。`docs/superpowers/` 视为历史归档，不再当契约、也不再往里写；上游同步台账统一落外层 `docs/06.upstream-sync/`、同步与治理脚本统一落外层 `scripts/`（`scripts/sync_upstream_audit.py`、`scripts/check_governance_consistency.py`），不在主仓 `kuaigeyun-mes/` 内另建并行同步目录或脚本。

**临时工作目录与一次性脚本**：所有会话级临时产物（同步预审 diff 包、三方合并中间文件、临时基线、一次性分析/批处理脚本）**一律只落外层 `.tmp/`**（如 `.tmp/sync-review/`、`.tmp/merge/`、`.tmp/scripts/`，已在 `.gitignore` 与 `.cursorignore` 双排除），并在本轮任务收口后清空；**禁止**在根仓或 `kuaigeyun-mes/` 下散建 `.sync*`、`.review*` 目录，也**禁止**把一次性脚本提交进 `scripts/` 或 `kuaigeyun-mes/riveredge-*/scripts/`（主仓既有上游历史脚本冻结不动，只卡增量）。

治理一致性自检（修改约束、规则或文档结构后必跑）：

```bash
python scripts/check_governance_consistency.py
```

## 后端 / Web

领域身份、隔离策略、模型目录与 Key、登录字段等细则写在对应需求/设计里，不在本文件展开。

- 路由只编排；规则在对应领域服务。新表结构走上文 aerich 迁移，不另起一套迁移目录。
- 前端新接口沿用 `riveredge-frontend` 现有请求方式。不要为局部需求升级 React / Vite / Ant Design。
- 后端测试统一放 `riveredge-backend/tests/`（可新建，随仓库 git 管理），不放仓库外目录（旧约定的仓库外目录 `C:\pytest` / `D:\pytest` 作废）。

验证（先进入 `kuaigeyun-mes/`）：

```bash
cd riveredge-backend && uv run pytest
cd riveredge-frontend && npm run build
```

## 交付

改动聚焦，遵循 `.cursor/rules/karpathy-guidelines.mdc`。不夹带重构或依赖升级。未经授权不用 `git reset --hard` / `git checkout --` / 批量删除。交付列出修改文件、影响端、实际跑过的命令与结果、未验证项。日志、API、SSE、toast 不得暴露凭据、cipher 或内部路径。
