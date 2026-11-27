# UniTable 列表 — 参考与禁例

## 路径速查

| 资产 | 路径 |
|------|------|
| 全局 rank | `riveredge-frontend/src/apps/kuaizhizao/pages/sales-management/shared/documentFieldAlignment.ts` |
| 仓储 rank | `.../warehouse-management/shared/warehouseDocListFieldRank.ts` |
| 布局引擎 | `riveredge-frontend/src/components/uni-table/uniTableLayoutEngine.ts` |
| 列宽常量 | `riveredge-frontend/src/utils/uniTableLayoutColumns.ts` |
| 叠列 | `riveredge-frontend/src/components/uni-table/stackedPrimaryColumn.tsx` |
| 徽章 | `riveredge-frontend/src/constants/statusBadges.ts` + `documentStatusColors.ts` |
| 进度列 | `.../sales-management/shared/DocumentPushProgressBar.tsx` |
| 审计叠列 | `.../pages/shared/documentAuditColumns.tsx` |
| 行操作目录 | `riveredge-frontend/src/components/uni-action/`（`actionCatalog.ts` 文案+排序 / `actionText.ts` kind+profile / `normalize.tsx` 图标 / `overflow.tsx` 直出折叠） |
| E2E 会话 | `riveredge-frontend/e2e/helpers/session.ts`（`STORAGE_STATE_PATH`；dev 8100 + 后端 8200） |
| 行缓存契约 | `.cursor/rules/unitable-row-cache.mdc` |

## 物流管理列表

路径：`pages/logistics-management/`（发货/运费/车辆/驾驶员/承运商；跟踪页为检索+时间轴，非 UniTable）

- 共享展示：`shared/logisticsListPresentation.tsx`（StatusTag / MarkerTag）
- rank：`GLOBAL_DOC_LIST_FIELD_RANK`（`bill_code` / `plate_number` / `logistics_*_stacked` / `lifecycle` 等）
- 对照：`freight-orders`、`vehicles`（主标识叠列 + lifecycle 右固 + persistence `*.v1`）

## 售后服务列表

路径：`pages/after-sales-service/`（售后中心为看板，非 UniTable）

- 共享展示：`shared/afterSalesListPresentation.tsx`
- rank：`GLOBAL_DOC_LIST_FIELD_RANK`（`dispatch_code` / `job_code` / `visit_code` / `asset_code` / `repair_mode` / `lifecycle` 等）
- 对照：`tickets`、`repair-orders`、`install-execution`（persistence `*.v1`）

## 绩效管理列表

路径：`pages/performance/`（排班管理为周矩阵 antd Table，非 UniTable）

- **逐页改造**：[unitable-list-stabilize](../unitable-list-stabilize/SKILL.md)；菜单序只认 kuaizhizao `manifest.json`
- 徽章：`components/performanceMeta.ts`（`renderActiveTag`/`renderYesNoTag` → MarkerTag；汇总 `renderSummaryStatusTag` → StatusTag）
- **稀疏默认**：业务列不堆叠（编码/名称/部门/员工分列）；仅 `buildDocumentAuditColumns` 叠列；至多一列 RemainderFlex（常挂名称/部门/员工）
- **稀疏加宽**：KeepWidth 按表头全文（含「元/时」）+ 表身估宽；样板 `employee-configs.v4` / `hourly-rates.v3` / `summaries.v2`
- rank：`performance_hourly_*` / `performance_employee_name` / `calc_type` / `weight` / `holidayDate` / `timeRange` 等进 GLOBAL
- 对照：`holidays`、`shifts`、`hourly-rates`、`kpi-definitions`、`employee-configs`、`summaries`
- 跳过：`shift-rosters`（周矩阵）、绩效工作台、报表壳
- **待改**：`work-calendar`（加班/停机两表仍叠列 + `valueType:'option'`）

## 主数据列表

路径：`apps/master-data/pages/{factory,warehouse,materials,supply-chain}/`（工艺 process / BOM 设计器另开）

- 共享展示：`utils/masterListPresentation.tsx`（启用/是否/类型 → MarkerTag）
- **特判**：多数基础资料业务列不堆叠（编码与名称分列 + keepWidth）；仅审计列走 `masterCrudCreatedUpdatedColumns` 叠列
- **物料管理例外**：`materials/management` 允许名码规格叠列 + 来源/工艺路线叠列（字段多、SKU 子行需要）
- rank：`MASTER_DATA_LIST_FIELD_RANK`（= GLOBAL）+ `alignProColumns`
- 对照：`factory/plants`（不叠）；`materials/management`（可叠，persistence `*.list-v2`）

## 轻财务（kuaicaiwu）

路径：`apps/kuaicaiwu/pages/{finance-management,cost-management,management-analysis}/`

跳过：财务/成本中心看板、成本报表分析页、月度结转向导、经营决策看板。

- 共享展示：`utils/financeListPresentation.tsx`、`utils/financeInvoiceStatusUi.tsx`（MarkerTag）；成本徽章 `utils/costUiLabels.ts`
- 主标识：`key: 'finance_doc_partner_stacked'`（伙伴名 + 单号，`UNI_TABLE_STACKED_PRIMARY_COLUMN_DEFAULTS`）
- 流程态：保留 `UniLifecycle`，列上必须 `key: 'lifecycle'` + `fixed: 'right'`
- rank：`GLOBAL_DOC_LIST_FIELD_RANK`（`finance_doc_partner_stacked` / `receivable_code` / `invoice_status` 等）+ `alignProColumns`
- 对照：`finance-management/receivables`、`cost-management/cost-rules`（persistence `*.list-v1`）

## 系统配置列表

路径：`pages/system/**`（系统配置门户六组：核心配置 / 用户管理 / 个人中心 / 数据中心 / 流程管理 / 监控运维）；个人任务在 `pages/personal/tasks`。

跳过：站点设置、业务配置中心、编号规则专用 UI、角色权限矩阵、个人资料/偏好/消息、文件管理、期初导入向导、非门户遗留页（设备/模具等）。

- 共享展示：`pages/system/utils/systemListPresentation.tsx`（启用/类型/是否 → MarkerTag；审批实例/登录结果/任务/备份等 → StatusTag）
- **特判**：配置主数据业务列不堆叠（名/码分列 + keepWidth），与主数据 plants 一致
- 流程态列：`key: 'lifecycle'` + `fixed: 'right'` + StatusTag（或 `renderSystemStatusTag`）
- rank：`GLOBAL_DOC_LIST_FIELD_RANK`（含 `username` / `account` / `app_code` / `dict_code` / `locale`）+ `alignProColumns`
- 对照：`users/list`、`menus`、`approval-processes/instances`、`login-logs`（persistence `*.list-v1`）

## 快研发列表（kuaiplm）

路径：`apps/kuaiplm/pages/{rd-projects,change-management,phase2/**}`

跳过：看板、阶段门模板设计器、知识库编辑器、项目详情内嵌 Table、BOM 设计器画布。

**菜单真源**：kuaiplm `manifest.json`。设计数据/工艺数据下挂的 `master-data/process/**`（图纸、发放、借阅、EBOM 列表等）**算快研发波次，禁止因路径在 master-data 就跳过**。

- 共享展示：`utils/plmListPresentation.tsx`（变更分类/类型 MarkerTag、变更状态 StatusTag）；阶段门文案 `components/kuaiplmMeta.ts`；Phase2 徽章 `components/phase2Meta.ts`
- 列表基建：`utils/plmListCore.ts`（审计叠列、`plmListActionColumn`）
- **研发项目列表**（对齐交付项目）：编号名称叠列（`project_name` + `UNI_TABLE_STACKED_PRIMARY_COLUMN_DEFAULTS`）；不展示项目类型、产品物料；当前阶段文本列 + 进度条 + 阶段进度余量列（色条/阶段名/评审人，`rdGateProgressCell`）；`UniLifecycle` + `key: lifecycle`
- **其余页特判**：变更/Phase2 业务列不堆叠（编码与名称分列 + keepWidth）；仅审计叠列
- 流程态：项目 `UniLifecycle` + `key: 'lifecycle'`；变更/需求/评审/FMEA `StatusTag` + `key: 'lifecycle'` + `dataIndex: 'status'`（`pinnedTabsField` 仍用 status）
- rank：`GLOBAL_DOC_LIST_FIELD_RANK`（含 `project_name` / `current_node_name` / `progress_percent` / `nodes` / `plm_rd_*`）+ `alignProColumns`
- 对照：`rd-projects`（persistence `*.list-v4`）、`change-management`、`phase2/requirements`

## 轻办公列表（kuaioa）

路径：`apps/kuaioa/pages/{approval,hr,compliance,assets,collaboration}/**`（均经 `components/KuaioaCrudListPage`）

细则 Skill：`.agents/skills/kuaioa/SKILL.md`

- 共享展示：`utils/oaListPresentation.tsx`；壳内 `buildDocumentAuditColumns` + `onTableDataChange`
- **特判**：业务列不堆叠；`statusPresentation`：`lifecycle`（审批单 → StatusTag 右固）| `marker`（台账 → MarkerTag）
- 审批：`auditWorkflow` → `UniWorkflowActions`；禁止手写 submit/revoke
- 类型列：`category` / `plan_type` / `license_type` / `asset_category` / `leave_type` / `seal_type` → MarkerTag
- rank：`GLOBAL_DOC_LIST_FIELD_RANK`（含 `request_code` / `purchase_code` / …）
- persistence 默认 `apps.kuaioa.*.list-v2`（改列后 bump）
- 对照：`approval/form-requests`（lifecycle）、`assets/registry`（marker）

## 快报表列表（kuaireport）

路径：`apps/kuaireport/pages/{ReportCenter,DashboardList,analysis-center/*}`；节点时效实现仍在 `kuaizhizao/pages/analysis-center/document-timing`（由 kuaireport 路由挂载）。

跳过：大屏/报表设计器与运行态查看器、效能中心 hub、处理效率图表页、物料全生命周期（专用追踪）、`materials/**` 装饰物料、快制造各模块下嵌套 `reports/**`（另波）。

- 共享展示：`utils/reportListPresentation.tsx`（发布态 StatusTag、分类/单据类型 MarkerTag）
- 报表中心 / 大屏中心：名码分列 + keepWidth；发布态 `key: 'lifecycle'` 右固；卡片与表格共用徽章 helper
- 全链路：`FullTracePage` 壳内 `alignProColumns`；SO/PO 状态 `renderDocumentStatusTag` + lifecycle；进度列 `DOCUMENT_PROGRESS_COLUMN_DEFAULTS`
- 节点时效：单据类型 MarkerTag；UniLifecycle；persistence `apps.kuaireport…list-v1`
- 对照：`ReportCenter`、`SalesOrderFullTrace`、`document-timing`

## 快数采列表（kuaiiot）

路径：`apps/kuaiiot/pages/{connections,products,devices,tags,alerts,edge-configs}`

跳过：数采中心 dashboard、数采链路 pipeline、设备抽屉内嵌实时/调试 Table。

- 共享展示：`utils/iotListPresentation.tsx`（在线/健康/类型/严重度/协议/启用 → MarkerTag；告警记录 → StatusTag）
- **特判**：配置主数据业务列不堆叠；仅告警记录 `key: 'lifecycle'` 右固
- rank：`GLOBAL_DOC_LIST_FIELD_RANK`（含 `tag_key` / `connection_type` / `health_status` / `is_online` / `agent_status` / `rule_type` 等）+ `alignProColumns`
- 对照：`connections`、`alerts`（records lifecycle）；persistence `apps.kuaiiot.pages.*.list-v1`

## KU-AI 列表（kuaiai）

路径：`apps/kuaiai/pages/knowledge`（当前唯一 UniTable）

跳过：Hub / Agents / Pulse（卡片与工作台）、Trust / Insights（看板内 antd Table）、Settings、Query / Guide 对话页、嵌入 widget。

- 共享展示：`utils/aiListPresentation.tsx`（`source_type` MarkerTag；索引态 StatusTag）
- **特判**：业务列不堆叠；索引状态 `key: 'lifecycle'` 右固
- rank：`GLOBAL_DOC_LIST_FIELD_RANK`（含 `source_type`）+ `alignProColumns`
- 对照：`knowledge`；persistence `apps.kuaiai.pages.knowledge.list-v1`

## 物料中心（各 Tab）

路径：`warehouse-management/batching-center/`（线边备料 / 产线补料 / 委外四类 / 倒冲异常）

| Tab | 列表实现 | 要点 |
|-----|----------|------|
| 线边备料 | `LineSidePrepSplitView` + 右栏 `BatchingTaskQueue(batching_draft)` | 左栏建议列表徽章 `MarkerTag`；右栏同任务队列叠列契约 |
| 产线补料 / 倒冲异常 | `BatchingTaskQueue` | 单号/工单、产品/物料双叠列；优先级 MarkerTag；lifecycle StatusTag 右固；persistence `tasks.*.v6` |
| 委外发料/收货/退料/退货 | `OutsourceMaterialPanel` | 单号+委外工单叠列；发料/退料物料名码叠列；lifecycle StatusTag；`WAREHOUSE_DOC_LIST_FIELD_RANK`；persistence `material-center.*.v1` |

产线补料样板对照：

- 双 `UNI_TABLE_STACKED_PRIMARY_COLUMN_DEFAULTS`（max 280），单号 `fixed: 'left'`
- 数量/品种 keepWidth；送达进度 `DOCUMENT_PROGRESS_COLUMN_DEFAULTS`（仅 material_call）
- 目标仓 + 需求时间叠列减列；`expandable.columnWidth: 48`

## 推荐列骨架（单据列表）

```tsx
alignProColumns([
  { key: 'document_no', dataIndex: 'document_no', fixed: 'left', ...UNI_TABLE_STACKED_PRIMARY_COLUMN_DEFAULTS, render: ... },
  // hideInTable 搜索列保留 dataIndex，key 勿与表内列冲突
  { dataIndex: '...', hideInTable: true },
  { dataIndex: 'xxx_type', width: 100, uniTableKeepWidth: true, render: (_, r) => <MarkerTag>...</MarkerTag> },
  { key: 'equipment_calibration_result', dataIndex: 'result', width: 100, uniTableKeepWidth: true, render: ... MarkerTag },
  { dataIndex: 'biz_date', width: 132, uniTableKeepWidth: true, valueType: 'date' },
  { dataIndex: 'applicant_name', width: 100, uniTableKeepWidth: true },
  ...buildDocumentAuditColumns(t),
  {
    title: t('...status'),
    key: 'lifecycle',
    dataIndex: 'status',
    fixed: 'right',
    hideInSearch: true,
    render: (_, r) => <StatusTag color={...}>{...}</StatusTag>,
  },
  { key: 'action', fixed: 'right', hideInSearch: true, render: ... },
], SALES_DOC_LIST_FIELD_RANK)
```

仓储库存类把 `SALES_DOC_LIST_FIELD_RANK` 换成 `WAREHOUSE_DOC_LIST_FIELD_RANK`。

## 设备 / 模具 / 工装对齐清单

同构页（保养/维修/报废/借用/校准等）必须：

1. 表内状态：`key: 'lifecycle'` + `fixed: 'right'` + `StatusTag`（或 `renderDocumentStatusTag`）
2. 结果/紧急度等：`MarkerTag`
3. rank key：`document_no`、`mold_code`/`tool_code`/`equipment_code`、日期、`applicant_name` 等落在 GLOBAL 已有段位
4. `columnPersistenceId` 以 `-equip-rank-v1`（或后续 bump）结尾

对照实现：`equipment-scrap`、`equipment-calibrations`、`mold-maintenances`。

## 展开行（expandable）

症状：表头与表体错位、邻列叠字、中间列巨宽空白。

根因：`scroll.x` 未计入展开列。

正确路径：

- UniTable `resolveLayoutPlan({ includeExpandable })` + `UNI_TABLE_EXPAND_COL_WIDTH`（48）
- 页面可写 `expandable={{ columnWidth: 48, ... }}`
- 禁止用抬主列 max / 灌余量掩盖错位

## primaryFlex 余量（血泪）

| 做法 | 结果 |
|------|------|
| max 内分配余量 | ✅ 主列略宽，其它 keepWidth 稳定 |
| max 吃满后把剩余像素灌进首列 | ❌ 所有带 `UNI_TABLE_STACKED_PRIMARY_COLUMN_DEFAULTS` 的页物料/主列半屏 |
| 单页 `uniTablePrimaryFlexMaxWidth: 560` | ❌ 局部「好看」、全局漂移 |

引擎在 `applyPrimaryFlexWidthPatch`：**禁止** max 后再灌首列。

## 操作列宽：先实测，再改（血泪，勿再靠推理）

FAI 首件检验曾连改三轮无效。**只要报「操作列宽不对」，第一步是量，不是改。**

### 宽度链（两段一条链，不是两个真源）

| 段 | 何时 | 值 |
|---|---|---|
| 首帧槽位预算 | 无行可测（含**空表**） | `resolveUniTableOperationWidthForSlots(slots)`；默认 slots=3 → **374** |
| 最终真源 | 有行 | 实测 `.uni-table-operation-actions` 内容宽 **+ 16**（单元格左右内边距） |

判读：`th` 宽 == 最宽行内容 + 16 → 链路正常，宽只能靠**减动作/短文案**收；`th` 宽 > 内容 + 16 → 余量拉伸（见下）。

单动作宽度实测（1280–1600 视口 / small / type=link + 图标）：**双字 64、四字 92、「更多」64–70、间距 4**。四字标签是全站最宽槽位——文案每多两字，列宽 +28。

### 参照基线（1600×900 实测，可直接对标）

| 页面 | 操作列 | 最宽行直出 |
|---|---|---|
| 来料检验 | **244** | 详情64 + 检验64 + 工作流0 + 撤回检验92 |
| 销售订单 | **176** | 详情64 + 撤销审核92 |
| FAI（整改后） | **284** | 详情64 + 标注64 + 审核64 + 更多64 |

合规页普遍 176–244。超过 300 基本是「动作太多 + 四字文案」，不是布局坏了。

### 实测配方（Playwright，非破坏性，约 10s/页）

前置：dev 8100 + 后端 8200 已跑；账号见 `e2e/helpers/session.ts`。临时 spec 用完即删。

```ts
test.use({ storageState: STORAGE_STATE_PATH })
// 该租户无数据时用路由拦截注入各状态样本行，不写库
await page.route('**/apps/kuaizhizao/fai-orders*', async (route) => {
  if (route.request().method() !== 'GET') return route.fallback()
  await route.fulfill({ status: 200, contentType: 'application/json',
    body: JSON.stringify({ items, total: items.length }) })
})
await page.goto(path)
// 操作列单元格常不满足 visible 判定 → 必须 state: 'attached'
await page.waitForSelector('.uni-table-container td[data-uni-op-col]', { state: 'attached' })
```

要量的字段（缺一项就会误判）：

- `th.uni-table-operation-cell` 宽、`th.uni-table-lifecycle-cell` 宽（应恒 80）
- 每行 `.uni-table-operation-actions` 的 `scrollWidth` + 各子按钮文案与宽度
- `table.style.width`（= scroll.x）、`table` 渲染宽、容器 `clientWidth`、`.ant-table-container col` 列表
- `.ant-table-body` 的 `scrollWidth` vs `clientWidth`（查横滚）

### 余量拉伸（引擎算对了、页面还是不对）

rc-table 给 table 写 `width: scroll.x` + `min-width: 100%`。列宽合计 < 容器时表格被拉到 100%，而 `table-layout: fixed` 把多出的像素**按比例摊给每一列**——实测过操作列 312→326、状态列 80→83。

现由 `UNI_TABLE_FILLER_COLUMN`（`utils/uniTableLayoutColumns.ts`）承接：不声明 width（`<col>` auto），`table-layout: fixed` 把多余像素只分给 auto 列，其余 keepWidth 列一像素不动；不够分时该列自然收成 0 宽、无内容不可见。配套：`getUniTableColumnScrollContribution` 返回 0（不改 scroll.x）、`hideInSetting` + `disable`（不进列设置）、`UNI_TABLE_FILLER_COLUMN_ORDER = 右固定组 - 1`（不落盘）。在 `finalizeUniTableColumns` 统一附加，**禁止**页面自建填充列或把余量改回按比例分配。

已知遗留：**空表**无行可测 → 操作列退回 374 预算，列少的页会多出几 px 横滚（如 FAI 5px）。属预算段固有行为，勿用页面 width 掩盖。

### 竞争源清单（本次全部踩过）

| 页面写法 | 后果 | 正解 |
|---|---|---|
| `uniActionRenderOptions: { directMax: 5 }` | 槽位 4 → 直出 5 个、列宽 444+ | 删掉，用全局 `ROW_ACTIONS_DIRECT_MAX` |
| `data-action-priority={12}` 手排顺序 | 与 `rowActionSortRank` 竞争 | 进 `VISUAL_PROFILE_SORT_RANK`（如 balloon-annotate=15，紧随详情10） |
| 页面传 `icon={...}` | 被 `defaultIconForRowActionWithKind` 覆盖，再被 `dedupeInlineRowIcons` 换成 FormOutlined → 同类行图标不一致 | 图标进 `normalize.tsx` 的 profile 分支 |
| `rowActionLabelKeep()` + 页面 `t('…')` | 文案第二真源，且易写成四字 | 进 `VISUAL_PROFILE_LABEL_FALLBACK` + `components.uniAction.*`（`locales/` 全语言齐全） |
| 手写「审核通过」四字 | 92px vs 目录「审核」64px | `rowActionKind('approve')`，文案交目录 |
| 操作列 `valueType: 'option'` + `key: 'action'` | 与 ProTable 原生 option 列行为叠加 | 对齐参照页：只 `key: 'action'` + `render` |

行操作真源：`components/uni-action/actionCatalog.ts`（文案/排序）、`actionText.ts`（`rowActionKind` / profile）、`normalize.tsx`（图标/色调）、`overflow.tsx`（直出与折叠）。新增一类专属动作 = 加一个 `RowActionVisualProfile`（文案 + 排序 + 图标三处齐全），页面只写 `{...rowActionXxx()} onClick`，连 children 都不传。

## 列宽自检口诀

1. 主列有没有无上限变宽？
2. keepWidth 列有没有被 CSS 表格拉成海？
3. 有没有 expandable 却未进 scroll.x？
4. 状态是否右固定且 solid？非状态是否 filled？
5. 新字段是否进了唯一 rank map 的正确段位？
6. persistence 是否 bump？

## 与 document-fields 的分工

| Skill | 管什么 |
|-------|--------|
| `document-fields` | 审计字段补全、详情 Descriptions、叠列语义（名/码、人/时） |
| `unitable-list` | 列宽、scroll.x、徽章 variant、lifecycle 右固定、rank 段位纪律、同类单据对齐 |

两者同时适用时：先满足 `unitable-list` 布局契约，再按 `document-fields` 补字段。
