---
name: detail-drawer
description: >-
  RiverEdge PC business-document detail drawer contract (销售订单/采购/工单/出入库/检验).
  Pilot is the sales-order drawer: single DetailDrawerTemplate, HALF_WIDTH,
  structured slots, basic-info rank, extra workflow/print, lazy full-chain Tab.
  Use when creating or editing 业务类单据详情抽屉 / DetailDrawerTemplate /
  XxxDetailDrawer / Linked*DetailDrawer, 基本信息字段排序, 右上角操作 extra,
  生命周期/明细/全链路, or fixing 抽屉滑入两次 / 关联单号不能点.
  基础资料/客商/厂区/物料/设备台账 use master-data-detail-drawer skill instead.
disable-model-invocation: false
---

# 业务类单据详情抽屉契约

适用：**业务单据**（有生命周期、审核、明细行、常有下推/全链路）。基础资料（编码+名称+启用）走 [master-data-detail-drawer](../master-data-detail-drawer/SKILL.md)。

目标：列表点开与关联单号点开是**同一套原版详情**；壳只滑入一次；关联单据在当前页嵌套打开。

**试点（唯一对照实现）**：销售订单。

| 层 | 文件 |
|----|------|
| 壳 | `apps/kuaizhizao/pages/sales-management/sales-orders/components/SalesOrderDetailDrawer.tsx` |
| 插槽内容 | 同目录 `SalesOrderDetailBody.tsx` 的 Provider + `*Pane`（**不要**再用导出的 `SalesOrderDetailBody` 当 `plainBody`） |
| 关联取数 | `components/linked-document-detail/drawers/SalesOrderLinkedDetailDrawer.tsx` |
| 模板 | `components/layout-templates/DetailDrawerTemplate.tsx` |

列表列宽/徽章 → [unitable-list](../unitable-list/SKILL.md)。列表列序与审计字段补全 → [document-fields](../document-fields/SKILL.md)。基础资料抽屉 → [master-data-detail-drawer](../master-data-detail-drawer/SKILL.md)。路径、反例、基本信息 rank 全表 → [reference.md](reference.md)。

## 唯一真源（禁止第二路径）

| 关注点 | 真源 | 禁止 |
|--------|------|------|
| 抽屉壳 | 单一 `DetailDrawerTemplate`；`open` 期间组件树不切换 | 加载/失败/有数据各 return 一棵 Template（会连续滑入两次） |
| 正文结构 | 插槽 `basic` / `collaboration` / `supplementary?` / `lines` / `timeline` | `plainBody` 再砌分区卡片；`columns`+`dataSource` 遗留；`customContent` |
| 单据头附件 | 懒 Tab `attachmentCenter`（可由 `traceDocument` 同 type/id 派生；`DocumentAttachmentCenterPane` + 聚合 API）；草稿编辑仍走表单 `DocumentAttachmentsField`；**已审核后补附件**走 `attachmentCenter.hostUpload` + 单据 `PATCH .../attachments`（销售订单试点） | `supplementary` 挂 `DocumentAttachmentsReadonly`；详情 `window.open` 下载旁路预览 |
| 列表 vs 关联 | 同一 `XxxDetailDrawer`；`LinkedXxxDetailDrawer` **只取数** | 关联入口另写 Brief / 精简 Descriptions；`SalesOrderDetailBody` 当关联正文 |
| 宽度 | `DRAWER_CONFIG.HALF_WIDTH`（业务单据） | 页面手写 `720`/`1000`/`50%`；基础资料误用本档 |
| 打开关联单据 | `LinkedDocumentDetailProvider.openLinkedDocumentDetail` | `navigate` 到列表再 `state.openXxxId`；按单号前缀猜类型 |
| 关联单号展示 | `detailDrawerDescriptionItems` / UniTable 自动挂链（列无自定义 `render`） | 占位 `render: r => r.xxx_code`；页面手写 `onClick` 开抽屉 |
| 全链路 | `traceDocument`（独立 Tab，切到才挂载） | 在 `collaboration` 里嵌 `DetailDrawerInlineFullChain`；打开抽屉就拉图 |
| 附件中心 | `attachmentCenter` 或 `traceDocument` 派生（独立 Tab，切到才请求） | 详情 supplementary 重复挂本单附件；客户端逐单 get 详情拼附件 |
| 加载/失败 | Template `loading` 遮罩；`error`+`onRetry` 用 `Result` | 失败直接 `onClose()`；`plainBody={<Spin/>}` 换壳 |
| 日期 | `valueType: 'date'\|'dateTime'` 或 `formatDateTimeBySiteSetting` | `formatDateTime` / 切片 ISO 当第二套时区 |
| 徽章 | 与列表同一套 `StatusTag` / `MarkerTag` | 详情 solid、列表 filled 分裂 |
| 详情 Tab 板块标题 | `DetailDrawerSection` `titleAccent`（默认开；主题色药丸竖条） | 手写 Card 标题；关装饰后单页再补 CSS |
| 基本信息字段序 | `GLOBAL_DOC_DETAIL_BASIC_FIELD_RANK` + `alignDescriptionColumns` + `detailDrawerDescriptionItems` | 手排 Descriptions `items`；页面另起 rank；默认误用列表 `GLOBAL_DOC_LIST_FIELD_RANK` |
| 基本信息列数 | 无码 `detailDrawerBasicColumn(false)` = 3；有 `basicExtra`（二维码）`detailDrawerBasicColumn(true)` = 2，码占右侧 1 列 | 有码仍 `column={3}` 挤成 4 栏；独立 Tab 详情页（设备/模具/工装台账）套用本规则 |
| 右上角操作 | `DetailDrawerTemplate.extra`；列表完整 / 嵌套 `XxxDetailReadonlyExtra` | `footer` 当标题按钮；嵌套塞编辑删除；`type="link"` 当标题按钮；`hasPermission('update')` 冒充审核 |

## 改抽屉工作流（必做）

```
- [ ] 1. 抽出 XxxDetailDrawer：open 时始终一棵 Template；order 未到用占位对象，loading 遮罩，失败 Result+重试
- [ ] 2. 正文只走插槽：basic / collaboration / lines / timeline（需要时 supplementary）
- [ ] 3. 列表页与 LinkedXxxDetailDrawer 都渲染该壳；Linked 只负责 get(id)+loading/error/zIndex
- [ ] 4. 关联单号列不要 dummy render；新类型先登 LINKED_DOCUMENT_DETAIL_TYPES 再挂链
- [ ] 5. 有上下游则传 traceDocument（附件中心可同参派生）；勿预加载全链路/附件中心
- [ ] 6. extra：列表完整操作（能力门控）；嵌套只读工作流+打印；顺序见「右上角操作」
- [ ] 7. 基本信息：列声明后 `alignDescriptionColumns(cols)`；新字段只加进 `GLOBAL_DOC_DETAIL_BASIC_FIELD_RANK` 同段位；有二维码用 `detailDrawerBasicColumn(true)` + `basicExtra`，全宽字段 `span` 与列数一致（2）
```

## 壳（试点写法）

`open === false` 可 `return null`。`open === true` 时：

1. `effectiveOrder = order ?? PLACEHOLDER`（仅挂 Provider，不展示业务）
2. `contentReady = Boolean(order)`；`showError = error && !contentReady && !loading`
3. **始终**渲染同一棵 `DetailDrawerTemplate`：`loading={showLoading}`；失败时 `plainBody={<Result extra=重试/>}`；未就绪的插槽传 `null` 或占位 `minHeight`
4. 同单刷新保留旧 `order`，换 `documentId` 再清空（见 `SalesOrderLinkedDetailDrawer`）

禁止：`if (loading) return <DetailDrawerTemplate plainBody={<Spin/>}/>` 再 `return <DetailDrawerTemplate basic=...>`。

## 插槽职责

| 插槽 | 内容 | 试点 |
|------|------|------|
| `title` | 单据名 + 次级色单号 + 复制 | `SalesOrderDetailDrawer` |
| `extra` | 标题栏右侧操作；仅 `contentReady` 时渲染 | 列表 `index.tsx` extra / `SalesOrderDetailReadonlyExtra` |
| `basic` | Descriptions 列数见下节「有二维码时」；字段序见「基本信息字段排序」；自定义字段夹在金额与备注之间 | `SalesOrderDetailBasicPane` / 工单有码对照 |
| `collaboration` | `UniLifecycleStepper`；标题后缀「下一步」；`collaborationAuditRecord` 出审核态 | `SalesOrderDetailCollaborationPane` |
| `supplementary` | 生命周期与明细之间的领域块（询价受邀供应商、合同回款摘要、发货 OQC 等）；**勿**再挂单据头附件 | 本单附件改走懒 Tab `attachmentCenter` |
| `lines` | 明细表；外层已包 `DetailDrawerLinesScroll` | `SalesOrderDetailLinesPane` |
| `timeline` | `DocumentTrackingTimelineBody` + 单据变更史 | `SalesOrderDetailTimelinePane` |
| `traceDocument` | `{ documentType, documentId, selfDocumentId, renderBriefActions? }` | 销售订单已传 |
| `attachmentCenter` | `{ documentType, documentId }`；已传 `traceDocument` 时可省略 | 无全链路但有单据身份时显式传（如货运单） |

## 基本信息列数（有二维码时）

抽屉里 `basicExtra` 放二维码时，字段区必须 2 列，码单独占右侧 1 列（`DRAWER_CONFIG.BASIC_SIDE_EXTRA_WIDTH`）。禁止字段再 3 列 + 码，视觉上变成 4 栏挤死。

| 场景 | Descriptions `column` | 全宽字段 `span` | 对照 |
|------|----------------------|-----------------|------|
| 无码（销售订单等） | `detailDrawerBasicColumn(false)` → 3 | 3 | `SalesOrderDetailBasicPane` |
| 有码（工单等） | `detailDrawerBasicColumn(true)` → 2 | 2 | `WorkOrderDetailDrawer` + `basicExtra` |
| 独立 Tab 详情页 | 本规则不适用，保持该页现有排法 | — | 设备/模具/工装台账 |

码只走 Template `basicExtra`，不要在 `basic` 里绝对定位或堆在字段下方。

## 基本信息字段排序

试点视觉：销售订单 `SalesOrderDetailBasicPane`（无码 3 列）。机械真源：`documentFieldAlignment.ts` 的 `GLOBAL_DOC_DETAIL_BASIC_FIELD_RANK`。

```tsx
const cols = alignDescriptionColumns([
  { title: t('...code'), dataIndex: 'order_code' },
  { title: t('...date'), dataIndex: 'order_date', valueType: 'date' },
  // 关联他单：dataIndex 仍是字段名，key 走关联段
  { title: t('...contract'), dataIndex: 'contract_code', key: 'linked_contract_code' },
])
const hasQr = Boolean(basicExtra)
<Descriptions
  column={detailDrawerBasicColumn(hasQr)}
  size="small"
  items={detailDrawerDescriptionItems(cols, record)}
/>
```

`alignDescriptionColumns` 默认已是详情 rank，勿再传入列表 `GLOBAL_DOC_LIST_FIELD_RANK`。

| Rank | 区块 | 键（示例） |
|------|------|-----------|
| 10–19 | 本单号 → 单据日 → 交期/有效期 → 版本 | `order_code` / `quotation_code` / `contract_code`（本单），`order_date`，`delivery_date`，`version_no` |
| 20–29 | 客户/供应商 → 联系人 → 电话 | `customer_name` / `supplier_name`，`customer_contact`，`customer_phone` |
| 40–49 | 关联单号 → 收货地址（span = 当前列数） | `sales_order_code`，`quotation_code_link`，`linked_contract_code`，`shipping_address` |
| 50–59 | 责任人 → 交货方式 → 付款条件 → 币种 | `salesman_name` / `buyer_name`，`shipping_method`，`payment_terms`，`currency_code` |
| 60–69 | 计价类型 → 折扣 → 数量/金额/费用 | `price_type`，`discount_amount`，`total_quantity`，`total_amount`，`total_fee_amount` |
| — | 自定义字段 | `CustomFieldsDetailSection`（夹在金额与备注之间，不进 map） |
| 80 | 备注（span = 当前列数：无码 3 / 有码 2） | `notes` |
| 88–91 | 状态 | `status`；协作区已有生命周期则省略 |
| 92–94 | 系统 | `created_*` / `updated_*` |

规则：

- 新字段只加进上表同段位，禁止页面 `items` 手排或另起 map。
- 本单号用单据自己的 `*_code`（10）；关联他单不要复用本单 key，用 40 段或显式 `key`。
- `*_code` 列不要 dummy `render`，交给 `detailDrawerDescriptionItems` 挂链；金额/打印旁路才自定义 `render`。
- 销售订单基本信息仍有手写 `items`（待迁）；改到该 Pane 时改为上表路径。

## 右上角操作

槽位：`DetailDrawerTemplate.extra`（Drawer 标题右侧）。未就绪 `extra={null}`。

壳接线（试点 `SalesOrderDetailDrawer`）：

```
contentReady ? extra ?? (showReadonlyActions ? <XxxDetailReadonlyExtra /> : null) : null
```

列表传入完整 `extra`；关联 `LinkedXxxDetailDrawer` 不传 `extra`，走只读默认。

容器：`DetailDrawerActions`（`Space size="small"`）。按钮用默认实心/默认 Button，**不要** `type="link"` `size="small"` 冒充行内操作（采购订单 extra 是反例）。工作流：`UniWorkflowActions` `theme="default"` + `{...rowActionKind('skip')}`（组件自管 RBAC）。

**从左到右（试点销售订单列表）**

| 序 | 按钮 | 显示条件 | 行为 |
|----|------|----------|------|
| 1 | 领域辅助（提醒等） | 有该能力则显示 | 开本页 Modal，不跳走 |
| 2 | 编辑 | `capabilities.update` + `canUpdate` | 关抽屉 → 独立编辑页 |
| 3 | 删除 | `capabilities.delete` + `canDelete` | `danger`；确认后刷新列表 |
| 4 | 工作流 | `UniWorkflowActions` 自管 | 提交/审核/反审等；`unifiedAudit` + `resourcePrefix` |
| 5 | 打印 | `capabilities.print` + `canPrint` | `useKuaizhizaoPrintModal`（`documentType` + `documentId`） |

**嵌套只读**（`XxxDetailReadonlyExtra`）：仅 4 + 5。不要塞编辑/删除/提醒。打印仍要 print 门控（只读 extra 漏检则补上，勿再裸显）。

门控真源：`useXxxCapabilities(record, useResourcePermissions(...))`（见 `useDocumentCapabilities.ts`）。禁止 `hasPermission(..., 'update')` 控制审核/打印。下推/主确认放 `footer`，不进 extra。

## 关联嵌套

1. 类型进 `LINKED_DOCUMENT_DETAIL_TYPES` + `linkedDocumentAutoLink` 的 PREFIX/EXPLICIT。
2. `LinkedXxxDetailDrawer` 只取数，渲染 **原版** `XxxDetailDrawer`（对照 `SalesOrderLinkedDetailDrawer`）。
3. Host 已加 `zIndexPopupBase + 60`；页面不必再叠一套 zIndex。
4. 无抽屉类型（如 `sales_return`、`shipment_notice`）保持纯文本，禁止假链接。

## 完成前自检

- 打开/关/再开只滑入一次；加载中标题栏已在，不是整抽屉重挂。
- 列表与关联单号点开的分区、生命周期、明细一致。
- 关联 `*_code` 可点且嵌套抽屉，不跳转列表。
- 全链路 Tab 默认不请求；切过去才加载。
- 基本信息顺序与 `GLOBAL_DOC_DETAIL_BASIC_FIELD_RANK` 段位一致，无手排。
- 有二维码：字段 2 列 + `basicExtra` 码 1 列；未把独立 Tab 详情页改成这套。
- 右上角：列表=辅助→编辑→删除→工作流→打印；嵌套=工作流+打印；无 link 按钮、无 update 冒充审核。
- 未引入第二套 Drawer/时区/徽章。
