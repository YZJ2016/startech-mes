---
name: uni-pull-query
description: >-
  RiverEdge PC UniPullQuery 取单弹窗外观与选择契约：列宽少横滚、状态用徽章、
  筛选下已选预览、默认仅本页选择（分段可开跨页）。Use when creating or editing
  UniPullQueryModal / useUniPullQuery / 取单窗口 / 选择来源单据, or fixing
  取单横滚 / 已选看不见 / 跨页丢选中.
disable-model-invocation: false
---

# 取单窗口（UniPullQuery）

改 **UniPullQueryModal / useUniPullQuery / UniMaterialBatchPicker / 各页取单列** 时先读本 Skill。壳是唯一真源，禁止页面再写第三套选单弹窗。

**选产品**：明细表「选择产品」走 `UniMaterialBatchPicker`，选择规则与取单同一套（`UniPullQuerySelectionBar`）。

**试点**：物流发货 `freight-orders`「选择来源单据」。

## 唯一真源

| 关注点 | 真源 | 禁止 |
|--------|------|------|
| 弹窗壳 | `UniPullQueryModal` + `useUniPullQuery` | 页面自写 Modal+Table 当取单 |
| 选产品壳 | `UniMaterialBatchPicker` | 页面自写「选择产品」Modal+Table |
| **来源回显（通用）** | BE `require_read_or_display("{prefix}")`；FE `loadPullSourceReferenceOptions` / `loadPullWarehouseReferenceOptions`（`PULL_SOURCE_REFERENCE`） | 取单候选只要来源 `:read`；筛选项直调 `listXxx` / `warehouses` list（逼开「查看」） |
| 筛选 | `UniPullQueryFilterBar`（范围分段 + 搜索） | 筛选项下方再叠一套搜索 |
| 已选预览 / 跨页 | `UniPullQuerySelectionBar`（筛选**下面**） | 只靠底部分页「已选 N 项」当预览 |
| 跨页选择 | 多选才显示 **仅本页（默认） / 跨页**；单选不显示 | 单选也画跨页分段；默认跨页 |
| 行缓存 | hook 内 `selectedRowsByKey`；确认用 `selectedRows` | 页面再备一份 `Map` 防跨页丢失 |
| 批量拉取上限 | `UNI_PULL_QUERY_MAX_FETCH_LIMIT`（100，与后端 `le=100` 一致） | `limit: 200` 打到需求计算/需求列表 |
| 需求计算取单（头表） | 服务端 `skip`/`limit`=`pageSize` + `view: 'options'` | `skip: 0` + `limit: 100` 再 `paginatePullRows`；拉全量明细 |
| 采购申请←需求计算 | 第一层开口采购件行；搜索只搜物料；来源单走 `filterExtra` Select；确认后弹「要求到货日期」再创建一张申请 | radio 选头表再预览；搜索框兼搜单号冒充来源筛；筛选项下再叠一行搜索；勾选后无日期确认直接建单 |
| 采购订单←申请/询价 | 第一层开口行；搜索只搜物料；来源单走 `filterExtra` Select；确认按供应商拆单 | radio 选头表再预览；`limit: 200` + `paginatePullRows` |
| 采购询价←申请 | 第一层开口申请行；搜索只搜物料；来源单走 `filterExtra` Select；确认一张询价 | radio 选头表再预览 |
| 收货通知←采购订单 | 第一层开口行；搜索只搜物料；来源单走 `filterExtra` Select；确认按供应商合并 | radio 选头表再预览 |
| 发货通知←销售订单 | 第一层开口行；搜索只搜物料；来源单走 `filterExtra` Select；确认按客户合并 | radio 选头表再预览选仓 |
| 送货单←销售出库 | 第一层开口行；搜索只搜物料；来源单走 `filterExtra` Select；确认按客户合并 | radio 选头表再预览 |
| 采购退货←采购订单 | 第一层开口行；搜索只搜物料；来源单走 `filterExtra` Select；确认按供应商合并；行上可选退货仓（有物料默认仓则预填） | radio 选头表再预览选仓；缺默认仓只报错不让选 |
| 销售退货←销售订单/出库 | 第一层开口行；搜索只搜物料；来源单走 `filterExtra` Select；确认按客户合并 | radio 选头表再预览选仓改数量 |
| 采购入库←采购订单/收货通知 | 第一层开口行；搜索只搜物料；来源单走 `filterExtra` Select；确认按供应商合并；行上可选入库仓（有物料默认仓则预填） | radio 选头表再预览；再 navigate 录入页；缺默认仓只报错不让选 |
| 销售出库←销售订单/发货通知 | 第一层开口行；搜索只搜物料；来源单走 `filterExtra` Select；确认按客户+默认仓合并 | radio 选头表再预览选仓；再 navigate 录入页 |
| 入库快捷销售退货 | 复用销售退货开口行 `listSalesOrderPullLines` + `pullFromSalesOrderItems` | 入库页再写一套 radio+预览 |
| 工单成品入库←工单 | 第一层开口成品行；搜索只搜物料；来源工单走 `filterExtra` Select；确认按工单拆单 | radio 选头表再预览；再 navigate 录入页 |
| 生产退料←领料行 | 第一层开口领料明细；搜索只搜物料；来源工单走 `filterExtra` Select；确认按工单拆单 | radio 选工单再预览选领料单 |
| 委外入库←委外工单 | 第一层开口行；`filterExtra` 含 `pull_type` 分段 + 来源委外工单 Select；确认按委外工单拆单 | radio 选头表再预览；再 navigate 录入页 |
| 生产领料←工单齐套行 | 第一层开口齐套物料行；搜索只搜物料；来源工单走 `filterExtra` Select；确认按工单拆单 | radio 选头表再预览；再 navigate 录入页 |
| 委外发料←委外工单 | 第一层开口发料行；搜索只搜物料；来源委外工单走 `filterExtra` Select；确认按委外工单拆单 | radio 选头表再预览；再 navigate 录入页 |
| 从需求创建需求计算 | 多选；确认后 `demand_ids` 合并一张计算 | 取单写成 radio；合并只留在新建 FormModal；确认后再开预览 |
| 需求计算←销售订单/销售预测 | 多选；确认后逐张建计算 | radio 选头表再预览；发明跨 SO/预测合并 |
| 采购退货←来料检验 | 多选检验单（一头一物料）；确认后逐张下推退货 | radio 选检验单再预览 |
| 来料检验←采购入库/客供来料 | 多选来源头；确认后整单建检验 | radio 选头表再预览；第三层 Modal |
| 配料中心←工单 | 多选工单；确认后逐张 `pullFromWorkOrder` 建备料单 | radio 选工单再预览填 FormModal |
| 报工选工序 | **保持 radio**（选一道工序） | 强行改成跨单开口行 |
| 过程/成品/OQC/返工/变更/合同等头表取单 | 选一张来源建一张下游，可保持 radio | 没有占用行语义时强行改成跨单开口行 |
| 单据流程状态 | `renderPullQueryDocStatus(t, value)` | 裸 `status` 列；页面自建 status map |
| 需求类型 / 业务模式 | `renderDemandTypeMarkerTag(t, v)` / `renderDemandBusinessModeMarkerTag(t, v)` | 裸 `demand_plan` / `MTS` |
| 审核状态 | `renderPullQueryReviewStatus(t, value)` | 裸 `review_status`；`PULL_STATUS_I18N` 等局部 map |
| 状态码规范化 | `normalizeLifecycleStageKey` → `translateLifecycleStageByKey` / `reviewStatus.*` | 大小写混用直接展示 CONFIRMED |
| 弹窗宽度 | `MODAL_CONFIG.PULL_QUERY_WIDTH`（1200，壳默认） | 页面再传 `LARGE_WIDTH` / 手写数字 |
| 列宽 | 定宽窄列 + 主列吃剩余；默认 `scroll.y` **不**写死 `scroll.x` | 默认 `tableScroll={{ x: 1180 }}` 逼出横滚 |

## 选择规则（培训可照此讲）

- **单选（radio）**：不显示「仅本页 / 跨页」；翻页保留当前选中，预览条只展示这一条。
- **多选仅本页（默认）**：翻页清空当前勾选。所见即所得，避免「翻走了还带着上一页」。
- **多选跨页**：勾选在翻页后保留；预览条可点关闭移除，也可「清除选择」一次清空。切回「仅本页」时只保留当前页勾选。
- 切换范围分段（可加载 / 全部 / 业务方向）仍清空勾选（候选集合变了）。
- **可加载 = 能勾选（唯一筛选源）**：`isXxxSelectable`（通常 `capability.allowed`）同时用于 `pagePullCandidates` / `filterByPullScope` 与 `isRowDisabled`。壳在非 `all` 分段会再按 `!isRowDisabled` 滤掉灰行。禁止另靠后端 `pullable_only` 当第二套列表条件。

## 列宽（少横滚）

1. 弹窗宽度用 `MODAL_CONFIG.PULL_QUERY_WIDTH`（1200，壳默认）；列能排下就不要 `EXTRA_LARGE` + 强制 `scroll.x`。
2. 单号 / 往来单位：单号定宽（约 168）+ 单位列不写 width（吃剩余）+ `ellipsis`；能叠则叠。
3. 方向 / 可取单 / 日期：`width` 100–112，徽章列不要超过 120。
4. 只有列确实超出弹窗时才传 `tableScroll={{ x, y: 360 }}`（如报工取工序）。
5. 表用 `tableLayout="fixed"`（壳已设），页面列须给窄列写 `width`，否则 ellipsis 不生效。

## 徽章

| 语义 | 组件 |
|------|------|
| 单据流程状态 | `StatusTag` |
| 可取单 / 已占用 / 业务方向 / 类型 | `MarkerTag`（filled） |

## 页面接入

```tsx
<UniPullQueryModal
  selectedRowKeys={q.selectedRowKeys}
  selectedRows={q.selectedRows}
  getRowLabel={(row) => row.source_code}
  onSelectedRowKeysChange={q.handleSelectedRowKeysChange}
  // 其余 open / columns / 筛选 / 分页照旧
/>
```

- `selectedRows` 必须传，跨页预览才能显示单号而不是内部 key。
- `getRowLabel` 可省略（壳按 `source_code` / `code` / `order_code` 等推断）。
- 确认只认 hook 的 `selectedRows`，不要页面再维护第二份选中 Map。

## 选产品（UniMaterialBatchPicker）

明细表批量选物料必须走该壳，选择条复用 `UniPullQuerySelectionBar`（文案 `components.uniPullQuery.*`）。

- 默认「仅本页」；翻页清空勾选。开「跨页」后预览芯片保留，可点关闭移除。
- 分类 / 来源筛选变化视为候选集合变了，清空勾选（与取单切范围一致）。
- 「是否有 BOM」「来源」用 `MarkerTag`，不要裸色字。
- 表 `tableLayout="fixed"`，默认只设 `scroll.y`，不要写死 `scroll.x` 逼出横滚。

## I18N（取单可见文案，禁止裸 key）

| 文案 | 真源 | 禁止 |
|------|------|------|
| 壳（搜索/范围/已选/跨页/清除） | `components.uniPullQuery.*` 进 `zh-CN`（遵循 `i18n-zh-cn-only.mdc`） | 页面硬编码中文 |
| 防重提示 / 可取单原因 | `*CapabilityReasonMessage(reason, t)` | 直接渲染 `capabilities.*.reason` |
| 单据/审核状态 | `renderPullQueryDocStatus` / `renderPullQueryReviewStatus`（内部走 `globalLifecycleI18n`） | 裸 `status` 列；`PULL_STATUS_I18N` 等页面 map |
| 后端 reason 码 | `CAPABILITY_REASON_MESSAGES` → 同步 `useDocumentCapabilities` 对应 map + `zh-CN` `app.kuaizhizao.*.capability.{code}` | map 漏码导致界面露出 `quotation.convert_sales_review.linked_contract` 这类裸码 |

新增后端 capability 码时，取单列会先 `t(prefix + '.' + code)`，再走 TS map，最后才是裸码。map 或 locale 任一漏了，中文环境也会把码当文案显示。

## 完成前自检

- 筛选下能看到已选芯片；默认「仅本页」；打开「跨页」后翻页芯片还在。
- 1200 宽弹窗下货运取单无横向滚动；可取单是 MarkerTag 徽章。
- 状态/审核状态列走 `renderPullQueryDocStatus` / `renderPullQueryReviewStatus`；无裸 `CONFIRMED`/`CLOSED` 英文码。
- 「选择产品」同样有预览条与仅本页/跨页；BOM/来源是徽章，无强制横滚。
- 可取单列走 `renderPullCapabilityTag`；壳默认 `PULL_QUERY_WIDTH`，不要再写死 `scroll.x`（报工取工序除外）。
- 新文案已进 `zh-CN` 的 `components.uniPullQuery.*`（遵循 `.cursor/rules/i18n-zh-cn-only.mdc`）。
- 防重提示列：后端新增 reason 已进对应 `*CAPABILITY_REASON_MESSAGES` 与 `zh-CN` `*.capability.*`；页面没有直接渲染 `capabilities.*.reason`。
- 可加载列表：`pagePullCandidates(rows, scope, page, pageSize, isSelectable)` + `isRowDisabled: !isSelectable`；不要再传 `pullable_only` 当第二套筛选。
- 来源筛选项 / 仓库：`loadPullSourceReferenceOptions` / `loadPullWarehouseReferenceOptions`；候选 API `require_read_or_display`；无直调来源 list 逼开「查看」。
- 无间隔号「·」作标题分隔。
