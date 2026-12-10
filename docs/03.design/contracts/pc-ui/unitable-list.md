# UniTable 列表布局契约

目标：同类单据字段对齐、少横滚、同类列靠拢、徽章统一；**改一页不得靠灌余量/抬 max 把问题赶到另一页**。

字段补全与审计见[单据字段](document-fields.md)，细节与反例见[列表参考](unitable-list-reference.md)。

跨模块逐页改造按[现有改造流程](../../../../.agents/skills/unitable-list-stabilize/SKILL.md)。

## 列序 × 列宽：各司其职（禁止互相竞争 / 重复定义）

| 职责 | 唯一真源 | 页面只声明 | 禁止 |
|------|----------|------------|------|
| **列序** | `*_LIST_FIELD_RANK` + `alignProColumns`（靠 `key` / `dataIndex` 查 rank） | 列身份 key 与 rank map **已有段位对齐** | 为改宽另起 key；用数组书写顺序 / `columns.sort` / 页面 order 冒充表体列序 |
| **列宽** | `resolveLayoutPlan` 三桶（SystemFixed / ContentKeepWidth / RemainderFlex） | 宽相关 flag：`width`+`keepWidth` / `uniTableRemainderFlex` / 系统 defaults | 为改宽改 key 导致 rank 漂移；页面给 SystemFixed 再写 width；列序与列宽两套数字互顶 |

**配合方式**：先定身份（key 进 rank）→ 再挂宽桶 flag。改宽时 **key/dataIndex 不动**；改序时 **只改 rank map 段位**，不动 width。同一关注点不得双写（禁止「页面数组序 + rank」双真源，禁止「页面 width + 引擎注入」双真源抢 SystemFixed）。

## 唯一真源（禁止第二路径）

| 关注点 | 真源 | 禁止 |
|--------|------|------|
| 普通单据列序 | `GLOBAL_DOC_LIST_FIELD_RANK` + `alignProColumns`（`documentFieldAlignment.ts`） | 页面内浅覆盖另起 map；`columns.sort`；为改宽换 key |
| 仓储单据列序 | `WAREHOUSE_DOC_LIST_FIELD_RANK`（唯一允许的领域旁路） | 再开第三张 rank map |
| 列宽物化 / scroll.x | `uniTableLayoutEngine.resolveLayoutPlan`（三桶契约，见下） | 页面手算 scroll.x；忽略 expand/selection |
| SystemFixed 列宽 | `uniTableLayoutColumns.ts` + UniTable `processedColumns` 注入 / 操作实测 | 页面给勾选/审计/状态/进度/操作写 width |
| 操作列宽 | `uniTableLayoutColumns` 槽位预算 + UniTable 实测动作条 | 页面 `width`/`minWidth`；另写 `ACTION_COLUMN_WIDTH` |
| 行操作文案 / 图标 / 排序 | `uni-action` 目录：`actionCatalog.ts` + `actionText.ts` + `normalize.tsx` | 页面传 `icon` / children 文案 / `data-action-priority` / `uniActionRenderOptions.directMax` |
| 主从叠列 | `stackedPrimaryColumn.tsx`（`UniTableStackedPrimaryCell` / `MaterialStackedCell` + defaults） | 手写两行 div 当主列且不设 keepWidth/flex 契约 |
| 状态徽章 | `StatusTag` / `renderDocumentStatusTag`（solid） | 状态列用 antd 裸 `Tag` 或不固定右侧 |
| 非状态徽章 | `MarkerTag`（filled） | 结果/优先级/类型/启用 用 solid 抢焦点 |
| 进度列 | `DOCUMENT_PROGRESS_COLUMN_DEFAULTS` | 另写进度列宽数字 |
| 工具栏新建文案 | `createButtonText`（i18n「新建XXX」）+ UniTable `showCreateButton`/`onCreate` | 裸 `common.create` / 只写「新建」；手写 Button 绕过 `createButtonText` |

## 工具栏新建（血泪，反复被纠正）

列表主按钮文案必须是 **「新建」+ 单据名**，与表头单号语义一致。

| 对 | 错 |
|----|----|
| `createButtonText={t('app….createButton')}` →「新建委托单」「新建销售订单」 | `t('common.create')` / 按钮 children 只写「新建」 |
| FormModal `title` →「新建委托单」/「编辑委托单」 | Modal 标题也用裸「新建」「编辑」 |
| 优先 UniTable `showCreateButton` + `onCreate`（自带 Alt+N 提示） | 无必要再手写 primary「新建」Button 塞进 `toolBarRender` |

样板：`salesOrder.create`、`quotation.createButton`、`salesReview.createButton`。

## 改列表页工作流（必做）

逐页治理时按对应 spec 的范围和验收推进。单页布局：

```
- [ ] 1. 定领域：仓储用 WAREHOUSE_*；其余 GLOBAL_*；新 key 只加进对应 map 同段位（列序职责）
- [ ] 2. 列宽桶：SystemFixed 用全局 defaults；ContentKeepWidth 写 width=minWidth+keepWidth；不确定内容最多一列 RemainderFlex（列宽职责；不改 key）
- [ ] 3. 徽章：状态→StatusTag(+key lifecycle+fixed right)；其余→MarkerTag
- [ ] 4. 有 expandable：依赖引擎 includeExpandable；可显式 columnWidth=48；勿漏计 scroll.x
- [ ] 5. alignProColumns(cols, RANK)；bump columnPersistenceId
- [ ] 6. 自检：改宽未改 key；改序未写 width；无「max 吃满后灌首列」；无页面级 primaryFlexMax 飙高
- [ ] 7. 稀疏配置类列表：业务列默认不叠；审计叠列保留；短标签禁止 RemainderFlex；**列少时 KeepWidth 适当加宽，同时满足表头全文与表身内容**（勿只按单元格数字估宽裁切表头）
```

## 「操作列宽不对」处置顺序（勿跳步）

1. **先实测再动手**：Playwright 量出 `th.uni-table-operation-cell` 宽、每行 `.uni-table-operation-actions` 内容宽、`table.style.width` 与容器 `clientWidth`（配方与选择器见 reference「操作列宽」）。
2. **对基线**：合规页 176–244（销售订单 176 / 来料检验 244）。>300 的成因几乎只有两个：直出动作过多、四字文案（92px vs 双字 64px）。
3. **判两类病**：`th` == 内容 + 16 → 内容病，靠**目录里的短文案 / 少直出**收窄；`th` > 内容 + 16 → 余量拉伸病，属引擎侧（已由填充列修掉，勿在页面补）。
4. **清竞争源**：页面 `directMax` / `data-action-priority` / 自传 icon / `rowActionLabelKeep` + 自写文案 / 操作列 `valueType: 'option'` 一律删除，改到 `uni-action` 目录真源。
5. 改完 bump `columnPersistenceId`，否则旧列宽缓存会让「已修好」看起来没修。

## 列宽三桶契约（全局唯一，禁止竞争源）

| 桶 | 列类型 | 谁写数字 | 行为 |
|----|--------|----------|------|
| **SystemFixed** | 勾选 48 · 更新时间叠列 120 · 状态/审核/生命周期 80 · 进度 80 · 操作（槽位→实测） | 仅 `uniTableLayoutColumns.ts` + UniTable 注入 | **任何情况下不拉伸、不参与余量分配** |
| **ContentKeepWidth** | 方案叠列/类型/版本/数量/日期等「内容已知」列 | 页面或 shared builder：`width === minWidth` + `uniTableKeepWidth` | 定宽；窄于视口时不抢余量 |
| **RemainderFlex** | 内容宽度不确定列（如质检步骤、客户名称） | `uniTableRemainderFlex` + `uniTablePrimaryFlex`；**禁止** `uniTablePrimaryFlexMaxWidth` | **吃掉全部剩余**；有此类列时 **禁止 filler** |

**默认页（无余量列）**：主标识叠列 `primaryFlex` + max 280；尾余由 `UNI_TABLE_FILLER_COLUMN` 吸收。

**推广样板**：质检方案（步骤 = RemainderFlex）；客户池 `customer-pool-width-v2`（`dataIndex: code` 保持 rank，仅挂 RemainderFlex）。

公式（有余量列）：`余量列宽 = layoutWidth − Σ其它列`（下限 `minWidth`）。
- **视口够用**：列宽合计 === `layoutWidth`（余量列吃满空隙），`scroll.x === layoutWidth`，**禁止横滚**。
- **仅当** `Σ其它列 + 余量minWidth > layoutWidth` 时才允许 `scroll.x > layoutWidth` 出现横滚；禁止「还有空位却撑出横滚」。
- **layoutWidth 真源**：`.ant-table-body/.ant-table-content` 的 `clientWidth`（滚动口），禁止用外层 `uni-table-container` 宽（会比滚动口宽几～十几 px → 假横滚）。

## 列宽策略（少横滚 + 不巨宽）

1. **SystemFixed**：勾选/更新时间(`buildDocumentAuditColumns`)/状态/进度/操作 — 页面勿写 width；更新时间识别 `uniTableAuditStackedColumn` 或 `dataIndex: updated_at`。
2. **主标识叠列**（单号/伙伴/物料名）：无 RemainderFlex 时用 `...UNI_TABLE_STACKED_PRIMARY_COLUMN_DEFAULTS`（`primaryFlex` + **max 280**）；有 RemainderFlex 时主标识若即余量列则只挂 remainder flag，**勿**再叠 max 280。
3. **ContentKeepWidth**（数量/仓库/批号/类型/版本）：`width` + `minWidth`（同值）+ `uniTableKeepWidth: true` + `resizable: false`。宽取 **max(表头全文+排序钮, 表身)**；稀疏列表（列少）宜比密集单据略宽，禁止表头裁切。
4. **RemainderFlex**（不确定内容列）：`minWidth` + `uniTableRemainderFlex`；**禁止** max 上限与 filler 并存；**禁止**为挂 remainder 改 key。
5. **徽章窄列**（单枚 MarkerTag）：`UNI_TABLE_MARKER_BADGE_COLUMN_DEFAULTS`（80）；页面勿另写数字。
6. **识别文本列**（项目名称等）：给足 `width`（如 200）+ `ellipsis`，勿无宽度被裁成半截。
7. **叠列减列**：能叠（名/码、人/时、库存/预留）就叠，少开独立列。
8. **同屏优先**：同类单据列集合对齐；改宽 bump `*-width-vN`，改序 bump `*-rank-vN`（勿混用一次改两项却只 bump 一次掩盖）。
9. **单据「明细」预览列**（销售/采购/仓储/售后等头表列表）：唯一真源
   `components/document-line-materials-preview`（底层 `inline-marker-tag-preview`）。
   前 2 条 `MarkerTag` +「等共 N 条」（**N=明细总数**）+ 字号继承正文 + `DOCUMENT_LINE_MATERIALS_COLUMN_WIDTH_FLAGS`（RemainderFlex）。
   禁止页面手写 Tag/`slice`/`等N项`；专用 rank key（如 `shipment_line_materials`）只覆盖 key，render 仍须走本助手。
   质检方案「质检步骤」同属 `inline-marker-tag-preview` 契约。
10. **多枚非状态徽章列**（角色/协作人/诊断/品牌型号等）：唯一真源
    `components/inline-marker-tag-preview` 的 `renderInlineMarkerTagGroup`（或带「等共 N」的 `renderInlineMarkerTagPreview`）。
    **禁止** `Space` 包徽章、外层 inline `span`、`marginTop` 微调、antd 裸 `Tag` 冒充 `MarkerTag`。

## 列序与同类靠拢

段位只增 key、不另起 map。同类语义必须同段（例：设备/模具/工装的 `document_no`→资产名→类型/结果→日期→人员→`lifecycle`）。

**识别字段靠前**：`project_name` 等项目/主题名紧跟客户（rank **16**），禁止丢进 75–80「偶发/关联」段排成倒数第二业务列。新单据页见[开工门禁](new-document-page.md)。

右固定组顺序（引擎契约）：`…业务列 → lifecycle(status) → action`。状态列必须 `key: 'lifecycle'`（或生命周期真字段）+ `fixed: 'right'`，避免与搜索用 `status` 列抢 ProTable state key。

改列宽时复用已有 rank key；需要新叠列身份时先加 rank，再挂宽桶——**禁止**「临时 key 改宽」导致列序漂移。

## 徽章

| 语义 | 组件 | 配色真源 |
|------|------|------|
| 单据/资产流程状态、执行状态 | `StatusTag` / `renderDocumentStatusTag` | `constants/documentStatusColors.ts`（draft/pending/active/success/danger/muted） |
| 审核相位 | `AuditPhaseBadge` | 同上（待审核=warning，与生命周期「待审核」同色） |
| 结果/优先级/类型/级别/启用等（单枚） | `MarkerTag` + `UNI_TABLE_MARKER_BADGE_COLUMN_DEFAULTS` | 业务标识，勿右固定冒充状态 |
| 多枚并排非状态徽章 | `renderInlineMarkerTagGroup` / `renderInlineMarkerTagPreview` | 同上；禁止 Space/span 分叉 |

禁止页面自建 `STATUS_COLORS`（紫/青/橙/金/极客蓝旁路）。新状态别名只加进 `documentStatusColors.ts`。

## 同类单据对齐

改模具/工装时对照设备页；改仓储库存对照库存/线边仓；改检验四单据共用 `qualityTableColumns` key。字段名与 rank key 对齐（校准结果：`key: 'equipment_calibration_result'` + `dataIndex: 'result'`）。

物料中心各 Tab：`batching-center/`（产线补料 / 倒冲用 `BatchingTaskQueue`；委外用 `OutsourceMaterialPanel`；线边备料右栏同队列契约，见 reference「物料中心」）。

售后列表样板：`after-sales-service/tickets` + `shared/afterSalesListPresentation.tsx`（见 reference「售后服务列表」）。

绩效列表样板：`performance/holidays` + `performance/components/performanceMeta.ts`（见 reference「绩效管理列表」）。

主数据列表样板：`master-data/pages/factory/plants` + `utils/masterListPresentation.tsx`（业务列不叠、仅审计叠列；物料管理可叠，见[列表参考](unitable-list-reference.md)）。另见[基础资料详情抽屉](master-data-detail-drawer.md)。

轻财务样板：`kuaicaiwu/finance-management/receivables` + `utils/financeListPresentation.tsx`（伙伴/单号叠列；流程态 UniLifecycle + `key: lifecycle`；见 reference「轻财务」）。

系统配置样板：`pages/system/users/list` + `pages/system/utils/systemListPresentation.tsx`（配置主数据不叠列；启用/类型 MarkerTag；审批/登录/任务/备份 StatusTag + `key: lifecycle`；见 reference「系统配置列表」）。

研发（kuaiplm）样板：`apps/kuaiplm/pages/rd-projects` + `utils/plmListPresentation.tsx`（研发项目编号名称叠列 + 阶段进度色条，对齐交付项目；变更/Phase2 业务列不叠、StatusTag + `key: lifecycle`；项目用 UniLifecycle；见 reference「快研发列表」）。

办公（kuaioa）样板：`apps/kuaioa/components/KuaioaCrudListPage` + `utils/oaListPresentation.tsx` + [轻办公契约](../apps/kuaioa/office-contract.md)（壳统一 align/徽章/审计叠列/UniWorkflowActions；审批 lifecycle；台账 MarkerTag）。

报表（kuaireport）样板：`apps/kuaireport/pages/ReportCenter` + `utils/reportListPresentation.tsx`（发布态 StatusTag + lifecycle；分类 MarkerTag；全链路壳 align；见 reference「快报表列表」）。

数采（kuaiiot）样板：`apps/kuaiiot/pages/connections` + `utils/iotListPresentation.tsx`（配置主数据不叠列；在线/类型/健康 MarkerTag；告警记录 StatusTag + lifecycle；见 reference「快数采列表」）。

AI（kuaiai）样板：`apps/kuaiai/pages/knowledge` + `utils/aiListPresentation.tsx`（来源类型 MarkerTag；索引态 StatusTag + lifecycle；见 reference「KU-AI 列表」）。

## 完成前自检

- 宽屏下无单列占 30%+ 空白，无表头/表体叠字。
- 有展开行时展开列已计入 scroll.x（引擎 + 可选 `columnWidth: 48`）。
- persistence id 已 bump，避免旧列宽缓存掩盖修复。
- 未改布局引擎「余量无上限灌首列」；未对单页抬 `uniTablePrimaryFlexMaxWidth` 当补丁。
- 改过操作列：有实测数据支撑（不是估的），且页面没留 `directMax` / 手写图标文案 / `data-action-priority`。

## 行缓存

报错「所选记录不在当前列表」的根因几乎总是：**在 `request` 里写入行缓存，被 `prefetchNextPage` 用下一页数据覆盖**。

## 唯一路径

| 用途 | 真源 | 禁止 |
|---|---|---|
| 当前展示页行数据（下推/批量/选中解析） | `onTableDataChange` | 在 `request` 内写 `tableRowsRef` / `listRowsRef` / `setTableRows` |
| 列表网络取数 | `request`（可被 prefetch 调用） | 用 prefetch 结果覆盖「当前页」缓存 |
| 预取意图 | `request(..., meta)` 且 `meta.purpose === 'prefetch'` | 把 prefetch 当展示页副作用入口 |

`enableRowSelection={viewType !== 'detailTable'}` 的单据列表：订单视图下 `onTableDataChange` 写入头表行即可；明细视图通常无勾选。

## 正确示例

```tsx
// request：只返回 data，不写行缓存
request={async (params, sort, filter, search) => {
  const res = await api.list(...)
  return { data: res.items, success: true, total: res.total }
}}
onTableDataChange={(rows) => {
  tableRowsRef.current = rows
}}
```

## 错误示例

```tsx
request={async (...) => {
  const items = ...
  tableRowsRef.current = items // ❌ prefetch 下一页会冲掉当前页
  return { data: items, success: true, total }
}}
```

## 自检

改 UniTable 列表的下推/批量前：搜索该页是否还有 `tableRowsRef.current =` / `listRowsRef.current =` 出现在 `request` 回调内。

```bash
cd riveredge-frontend && python scripts/scan_unitable_row_cache.py --fail-on high
```
