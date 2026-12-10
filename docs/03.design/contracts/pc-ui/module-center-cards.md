# 模块中心瀑布流卡片目录

布局契约见[模块中心](module-center.md)。试点页：`apps/kuaizhizao/pages/sales-management/dashboard/index.tsx`。

**五段**：Todos → Urgent → Primary（成对相邻）→ Secondary → Analytics。事项卡一律挂载，空态 Empty/空表。

新卡只吃已有列表或 summary API；无接口只登记，不写假卡。

---

## 销售中心

路径：`/apps/kuaizhizao/sales-management/dashboard`  
页：`pages/sales-management/dashboard/index.tsx`

| 段 | 卡 | 数据源 |
|----|-----|--------|
| Todos | 销售待办 | `getTodosByModule('sales')` |
| Primary | 订单交付跟踪 | `listSalesOrders` 筛待发货 |
| Urgent | 逾期发运 | 同上 + 交期 |
| Secondary | 今日待跟进 / 最近跟进 | `getSalesFollowUpStats` / `customerFollowUpApi.list` |
| Primary | 待处理报价 | `listQuotations` |
| Secondary | 合同执行与预警 | `salesContractApi` |
| Analytics | 业绩走势 / 销售排行 | `getSalesReport` / `getSalesTop10` |

---

## 采购中心

路径：`/apps/kuaizhizao/purchase-management/dashboard`  
页：`pages/purchase-management/dashboard/index.tsx`

| 段 | 卡 | 数据源 |
|----|-----|--------|
| Todos | 采购待办 | `getTodosByModule('purchase')` |
| Primary | 待处理采购申请 | `listPurchaseRequisitions` |
| Primary | 待到货采购订单 | `listPurchaseOrders` |
| Urgent | 逾期未到货 | `listPurchaseArrivalWarnings` |
| Analytics | 采购趋势 / 物料 TOP | summary + top10 API |

---

## 仓储中心

路径：`/apps/kuaizhizao/warehouse-management/dashboard`  
页：`pages/warehouse-management/dashboard/index.tsx`

| 段 | 卡 | 数据源 |
|----|-----|--------|
| Todos | 仓储待办 | `getTodosByModule('warehouse')` |
| Urgent | 库存预警 SKU | `inventoryAlertApi.list` |
| Primary | 待出库 / 待入库 | `getWarehouseDashboardSummary` |
| Analytics | 出入库日趋势 / 库存结构 | trend + summary |

---

## 制造中心

路径：`/apps/kuaizhizao/production-execution/dashboard`  
页：`pages/production-execution/dashboard/index.tsx`

| 段 | 卡 | 数据源 |
|----|-----|--------|
| Todos | 制造待办 | `getTodosByModule('manufacturing')` |
| Primary | 待排程 / 在制工单 | WO list |
| Urgent | 逾期工单 | WO list |
| Secondary | 生产播报 | broadcast API |
| Analytics | 产出趋势 / 工单状态分布 | summary + trend |

---

## 设备中心

路径：`/apps/kuaizhizao/equipment-management/dashboard`  
页：`pages/equipment-management/dashboard/index.tsx`

| 段 | 卡 | 数据源 |
|----|-----|--------|
| Todos | 设备待办 | `getTodosByModule('equipment')` |
| Urgent | 滚动异常 | board alerts feed |
| Primary | 待处理故障 / 待执行点检 / 保养到期 / 备件低库存 | 各 list API |
| Analytics | 故障报修趋势 / 设备状态分布 | trend + pie |

---

## 委外中心

路径：`/apps/kuaizhizao/outsource-management/dashboard`  
页：`pages/outsource-management/dashboard/index.tsx`

| 段 | 卡 | 数据源 |
|----|-----|--------|
| Urgent | 逾期工单委外 | `outsourceWorkOrderApi.list` |
| Primary | 在制工单委外 / 在制工序委外 | WO + `outsourceOrderApi.list` |
| Primary | 待发料 / 待收货工单 | WO 发收量对比 |
| Secondary | 草稿待下达 | WO draft |
| Secondary | 近期发料 / 近期收货 | issue + receipt list |
| Analytics | 工单委外状态结构 | WO 状态计数 |

无 outsource todos 前缀，不挂待办卡。

---

## 质检中心

路径：`/apps/kuaizhizao/quality-management/inspection-center`  
页：`pages/quality-management/inspection-center/index.tsx`

| 段 | 卡 | 数据源 |
|----|-----|--------|
| Todos | 质检待办 | `getTodosByModule('quality')` |
| Primary | 来料待检 / 过程待检 | `incomingInspection.list` / `processInspection.list` status=待检验 |
| Urgent | 质量异常处置 | anomalies API |
| Primary | 不合格品待处理 | NC ledger list |
| Secondary | 待检分类型汇总 | inspection center summary |
| Analytics | 质量合格率趋势 | summary trend |

---

## 交机项目中心

路径：`/apps/kuaizhizao/delivery-project/dashboard`  
页：`pages/delivery-project/dashboard/index.tsx`

| 段 | 卡 | 数据源 |
|----|-----|--------|
| fullWidth | 项目进度甘特 | `deliveryProjectApi.dashboard` |
| Urgent | 预警清单 / 逾期节点 | dashboard |
| Primary | 开放问题 | `deliveryIssueApi.list` |
| Secondary | 最近项目 | dashboard recent |
| Secondary | 节点汇报待审 | `deliveryNodeReportApi.list` status=submitted |

无 delivery todos 前缀。

---

## 财务中心

路径：`/apps/kuaicaiwu/finance-management/dashboard`  
页：`apps/kuaicaiwu/pages/finance-management/dashboard/index.tsx`

| 段 | 卡 | 数据源 |
|----|-----|--------|
| Primary | 待收款 / 待付款 | finance todos |
| Urgent | 逾期应收 / 即将到期票据 | todos |
| Secondary | 成本待办 / 经营关注点 | cost + insights |
| Analytics | 应收账龄 / 应付账龄 | aging charts |

---

## PLM 中心

路径：`/apps/kuaiplm/dashboard`  
页：`apps/kuaiplm/pages/dashboard/index.tsx`

| 段 | 卡 | 数据源 |
|----|-----|--------|
| fullWidth | 项目进度甘特 | PLM dashboard |
| Primary | 我的待办 / 逾期任务 / 待评审门径 | task APIs |
| Secondary | 在研项目 / 设计变更待办 | project + change APIs |

---

## 办公中心

路径：`/apps/kuaioa/workbench`  
页：`apps/kuaioa/pages/workbench/index.tsx`

| 段 | 卡 | 数据源 |
|----|-----|--------|
| Primary | 待审批 / 我提交的待审 | approval APIs |
| Urgent | 即将到期证照 / 上岗证 | license APIs |
| Secondary | 公告 | announcement feed |

---

## ESD 看板

路径：`/apps/industry-electronics/esd/dashboard`  
页：`apps/industry-electronics/pages/esd/dashboard.tsx`

| 段 | 卡 | 数据源 |
|----|-----|--------|
| Urgent | 滚动异常 | `industryElectronicsEsdApi.getBoard` alerts |
| Analytics | 设备状态结构 | `board.status_breakdown` |

---

## 计划中心（例外）

路径：计划管理控制塔  
页：`pages/plan-management/production-plans/ProductionControlTower.tsx`  
KPI + 快捷 + `fullWidthRow` 协调跟踪面板，不套瀑布流。
