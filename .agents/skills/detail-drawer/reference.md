# 详情抽屉 — 路径与反例

## 路径速查

| 资产 | 路径 |
|------|------|
| 业务单据试点壳 | `riveredge-frontend/src/apps/kuaizhizao/pages/sales-management/sales-orders/components/SalesOrderDetailDrawer.tsx` |
| 试点插槽 | `.../SalesOrderDetailBody.tsx`（`Provider` + `*Pane` + `ReadonlyExtra`；`SalesOrderDetailBody` 仅遗留兼容） |
| 试点关联取数 | `riveredge-frontend/src/components/linked-document-detail/drawers/SalesOrderLinkedDetailDrawer.tsx` |
| Provider / Host | `.../linked-document-detail/LinkedDocumentDetailContext.tsx` |
| 类型登记 | `apps/kuaizhizao/utils/linkedDocumentDetail.ts` |
| 自动挂链 | `apps/kuaizhizao/utils/linkedDocumentAutoLink.ts` |
| 模板 | `components/layout-templates/DetailDrawerTemplate.tsx` |
| Descriptions 转换 | `components/layout-templates/detailDrawerDescriptionItems.tsx` |
| 区块卡片 | `DetailDrawerSection.tsx`（由 Template 包插槽，页面勿再套一层） |
| 明细横滚 | `DetailDrawerLinesScroll.tsx`（`lines` 插槽已包） |
| 标题 extra | `DetailDrawerActions.tsx`；试点列表 extra 在 `sales-orders/index.tsx`；只读 `SalesOrderDetailReadonlyExtra` |
| 能力门控 | `hooks/useDocumentCapabilities.ts`（`useSalesOrderCapabilities`）+ `useResourcePermissions` |
| 工作流按钮 | `components/uni-workflow-actions` + `rowActionKind('skip')` |
| 打印 | `apps/kuaizhizao/hooks/useKuaizhizaoPrintModal` |
| 宽度 | `components/layout-templates/constants.ts` → `DRAWER_CONFIG.HALF_WIDTH` |
| 有码时字段列数 | `detailDrawerBasicColumn(true)` → 2；码走 `basicExtra`。独立 Tab 详情页除外 |
| 详情字段段位 | `apps/kuaizhizao/pages/sales-management/shared/documentFieldAlignment.ts` → `GLOBAL_DOC_DETAIL_BASIC_FIELD_RANK` + `alignDescriptionColumns` |
| i18n 分区名 | `app.uniDetail.sectionBasic` / `sectionCollaboration` / `sectionLines` / `sectionTimeline` / `tabDetail` / `sectionFullChain` |

基础资料抽屉另见 [master-data-detail-drawer](../master-data-detail-drawer/SKILL.md)。

## 试点结构（复制此分层）

```
列表页 extra（完整操作）
        │
        ▼
XxxDetailDrawer          ◄── LinkedXxxDetailDrawer（只 get + loading/error/retry）
  Provider（生命周期/跟踪/打印）
  DetailDrawerTemplate     始终一棵
    title / extra / loading / plainBody=Result?
    basic / collaboration / lines / timeline
    traceDocument → 独立 Tab（懒挂载）
```

## 反例（禁止照抄）

以下 Linked 抽屉仍是**第二套精简正文 + 加载/有数据双壳**，改到它们时按试点迁到该单据列表页的原版 `XxxDetailDrawer`，不要继续补丁。

- `PurchaseOrderLinkedDetailDrawer.tsx`：`if (loading) return Template(plainBody=Spin)` 再 `return Template(basic=...)`；失败 `onClose()`；日期 `formatDateTime`
- `WorkOrderLinkedDetailDrawer.tsx`：同上双壳；标题 `"菜单 - 单号"`；关联失败直接关掉
- 其它 `components/linked-document-detail/drawers/*` 若未委托原版壳，一律视为待迁

`SalesOrderDetailBody`（自带 `DetailDrawerSection` 的 plainBody 拼装）**禁止**作为关联入口；列表/关联只走 `SalesOrderDetailDrawer` 插槽。

## 血泪

| 现象 | 根因 | 修法 |
|------|------|------|
| Drawer 连续滑入两次 | `open` 期间切换两棵 `DetailDrawerTemplate`（loading 树 ↔ 内容树） | 单一壳 + `loading` 遮罩 |
| 关联单号黑色不可点 | 列/Descriptions 写了 dummy `render` | 删 `render`，走自动挂链 |
| 点单号跳到列表 | `navigate(... state: { openXxxId })` | `openLinkedDocumentDetail` |
| 打开详情卡顿 | 全链路随抽屉挂载 | 只传 `traceDocument`，切 Tab 再加载 |
| 刷新闪空白 | 同 id 重拉时 `setOrder(null)` | 同 id 保留 prev，换 id 再清空 |
| 失败抽屉消失 | `catch` 里 `onClose()` | `error` + `Result` + `onRetry` |
| extra 像表格行按钮 | `type="link"` `theme="link"` 放进标题栏 | 默认 Button + `UniWorkflowActions theme="default"` |
| 嵌套抽屉能改单 | Linked extra 复制了编辑/删除 | 只读 `XxxDetailReadonlyExtra` |

## 迁其它单据时

1. 列表页已有详情 UI → 抽成 `XxxDetailDrawer`（插槽），列表改为渲染它。
2. `LinkedXxxDetailDrawer` 删掉本地 Descriptions/Table，改为取数后渲染该壳（`showReadonlyActions`）。
3. 基本信息：`alignDescriptionColumns` + `detailDrawerDescriptionItems`；金额/打印旁路才自定义 render。新字段只加进 `GLOBAL_DOC_DETAIL_BASIC_FIELD_RANK` 同段位。
4. 日期改站点格式；状态改与列表同一徽章。
5. 不要为「关联只要只读」再维护一份字段清单。
6. extra：列表完整操作对齐销售订单顺序；嵌套只走 `XxxDetailReadonlyExtra`。

## 基本信息 rank 全表

与 SKILL「基本信息字段排序」段位一致；键列表以 `GLOBAL_DOC_DETAIL_BASIC_FIELD_RANK` 为准。

| Rank | 键 | 区块 |
|------|----|------|
| 10 | `order_code` `quotation_code` `contract_code` | 本单号 |
| 11 | `order_date` `quotation_date` `contract_date` | 单据日 |
| 12–13 | `delivery_date` `valid_*` | 交期/有效期 |
| 14 | `version_no` | 版本 |
| 20 | `customer_name` `supplier_name` | 主体 |
| 21–22 | `customer_contact` `customer_phone` | 联系 |
| 40–41 | `quotation_code_link` `linked_contract_code` `sales_order_code` | 关联他单 |
| 45 | `shipping_address` | 地址 span 3 |
| 50 | `salesman_name` `buyer_name` | 责任人 |
| 51–53 | `shipping_method` `payment_terms` `currency_code` | 条款 |
| 60–66 | `price_type` `discount_amount` `total_quantity` `total_amount` `total_fee_amount` `released_amount` `remaining_amount` | 计价金额 |
| 80 | `notes` | 备注 |
| 91 | `status` | 状态（生命周期区已有则省略） |
| 92–93 | `created_*` `updated_*` | 系统 |

未登记键落到 `DEFAULT_UNRANKED_FIELD_RANK`（91.5），会插在备注与系统字段之间——发现即补进上表同段，禁止依赖这个落点当排序。
