---
name: kuaizhizao-report
description: >-
  RiverEdge PC 快制造系统自带报表（KuaizhizaoReport / UniReport）规范化契约：
  中国式严肃账表、筛选进功能区、禁止颜色徽章与报表复制按钮、明细一行一物料、
  菜单用语跟项目、i18n（默认 zh-CN）。Use when creating or editing kuaizhizao reports /
  销售报表 / 订单明细表 / UniReport / KuaizhizaoReport, or fixing 报表彩标 /
  职员销汇总 / 筛选占高 / 报表复制图标.
disable-model-invocation: false
---

# 快制造系统自带报表

改 **KuaizhizaoReport / UniReport / `pages/**/reports/`** 时先读本 Skill。已完成：**销售 11 张**、**计划 3 张**、**采购 5 张**、**生产执行 9 张**、**质量管理 6 张**、**设备运维 15 张**、**仓储 6 张**、**绩效 2 张**。物流 / 售后无报表菜单，不建。

报价单和销售订单等业务单据列表的复制图标与状态展示遵循 [UniTable 列表契约](../../../docs/03.design/contracts/pc-ui/unitable-list.md)。

## 唯一真源

| 关注点 | 真源 | 禁止 |
|--------|------|------|
| 页壳 | `KuaizhizaoReport` → `UniReport` `queryTable` | 页面自写 ProTable 当报表；`ListPageTemplate.statCards` / 工具栏「指标卡」 |
| 取数 | `ReportService.get_{domain}_report` | 页面拼第二套 API |
| 筛选位置 | UniReport → UniTable `searchPlacement="toolbarLeft"` | 表上再占一行搜索；负 margin 压高度 |
| 统计期间 | UniReport `ReportPeriodFilter` → `searchParamsRef.date_range` | 页面 `hideInTable` `dateRange` 列；`dateRangeKeys`；`equipmentReportColumns.dateSearch` |
| 列头排序筛选 | UniReport `applyUniReportColumnQuery` + 后端 `finalize_report_items` | 页面逐列 `sorter` / `filterDropdown`；服务内 `.offset().limit()` 分页 |
| 请求参数 | `buildKuaizhizaoReportRequestParams` / `fetchKuaizhizaoReport` | 生产域单独 `order_by` 旁路；自定义 request 手算 skip |
| 自定义 API | `createKuaizhizaoCustomReportRequest` + `mapLegacyReportDateQuery` | 模具/工装页裸 `params.current * pageSize` |
| 报表视图切换 | `beforeSearchButtons` + KuaizhizaoReport `params.reportType`（切换即重取） | `children` 再占一行；只改列不 reload |
| 表体限高 | `uniReportScrollPolicy`：仅「有固定合计 / 无合计」两种；表头底实测扣分页（+合计） | `calc(100vh - REPORT_* extra)`、slack、`fillViewportBody`、整页 scrollHeight 再强制限高 |
| 状态 / 类型 | 单元格 `documentStatus.*`；筛选只出后端枚举码各一次 | 中文别名塞进 valueEnum 导致「待审核」重复；`Tag` / `Progress` |
| 字典列 | `SYSTEM_DICTIONARY_FIELD_CODES` → `systemDictionary.{code}.item.{value}.label` | 裸 dataIndex 出 QUALITY_ISSUE；`salesReturn.dict.*` 第二套 map |
| 报表复制 / 链接 | UniReport `stripReportCopyable`：`copyable: false` + `skipLinkedDocumentLink` | 单号旁复制图标、蓝字挂抽屉（仅报表） |
| 单元格溢出 | UniReport：长码省略；`unit` / `material_unit` keepWidth | 无 ellipsis 叠邻列；单位窄列被弹性挤没 |
| 单位展示 | `MaterialUnitLabel`（单位主数据） | `DictionaryLabel dictionaryCode="unit"`（码不存在，列空白） |
| 合计行 | 与表体同列对齐；金额走 ProField money（含 ¥） | 合计另写 toLocaleString 丢币种；左对齐对不齐数字 |
| 内部 id | 不展示、不导出给人看 | 已选芯片 / 列值回退 `id` |
| 菜单名 | 项目用语 + i18n `app.kuaizhizao.menu.reports.*`（默认只补 `zh-CN`） | 「职员」「销汇总」缩写；间隔号 |
| 人列 | 「销售人员」 | 职员 / 销售人 |
| 列文案 | `app.kuaizhizao.reports.*` 进 `zh-CN`（遵循 `i18n-zh-cn-only.mdc`） | 只写 `defaultValue` |

## 表体限高（唯一源）

真源：`components/uni-report/uniReportScrollPolicy.ts`。`UniTable reportLayout` 只消费它。

| 形态 | 何时 | 怎么算 |
|------|------|------|
| 有固定合计 | 传入 `summary`，合计行已挂上 | 滚动口内容底 − 表体顶 −（合计缝/高 + 分页缝/高/margin + 托盘剩余）；再按 box-sizing 换成 maxHeight |
| 无合计 | 无 `summary` | 同上，表体下不含合计 |

合计或分页未挂上则本帧不限高。禁止像素常数、禁止列表 vh 公式、禁止 `fillViewportBody`。

## 中国式账表

对照用友/金蝶账表，不是看板：

1. **明细表一行一物料**，头表字段（单号、日期、客户、人员）在行上重复。
2. **列序**：单号 → 日期 → 客户编码/名称 → 物料编码/名称/规格/单位 → 数量/单价/金额 → 交期与执行 → 销售人员 → 备注。
3. **进度 / 占比**：`85%` 文本，不要进度条。
4. **是否逾期**：`已逾期` / `正常` 或 `逾期 N 天`，不要彩标。
5. **汇总表**带笔数、金额、占比；列过少且补不出有效信息才考虑废表。
6. 改列后 **bump** `columnPersistenceId`。

## 销售试点菜单名

| 禁止 | 必须 |
|------|------|
| 职员销汇总 | 销售人员汇总 |
| 存货销汇总 | 存货销售汇总 |
| 客户销汇总 | 客户销售汇总 |
| 存货销排行 | 存货销售排行 |

路径与权限码不动，只改文案（默认 `zh-CN`）。菜单约 8 字内。

## 计划管理（第 2 模块，3 张）

| 菜单 | reportType | 真源 |
|------|------------|------|
| 需求计划明细 | `demand_detail` | Demand + DemandItem 一行一物料 |
| 物料短缺预警 | `material_shortage` | InventoryAlert（low_stock） |
| 计划达成率 | `fulfillment` | Demand + DemandItem；`plan_code` = `demand_code` |

菜单「计划达成率分析」改为「计划达成率」。未进菜单的 `purchase-plan-comparison` / `capacity-load-analysis` 不建。

## 采购管理（第 3 模块，5 张）

| 菜单 | reportType | 真源 |
|------|------------|------|
| 采购申请跟踪 | `requisition_tracking` | PurchaseRequisition + Item 一行一物料 |
| 采购订单查询 | `po_query` | PurchaseOrder + Item 一行一物料（禁止只出头表） |
| 采购执行进度 | `po_progress` | PO 行：已收/未收/进度%/逾期 |
| 供应商交货统计 | `supplier_delivery` | 入库按供应商汇总：笔数/数量/金额/及时率 |
| 采购对账 | `purchase_recon` | PO 头 + 入库金额 + 发票 + 应付已付 |

未进菜单的比价/成本趋势/交期/质量率保持下线，不建。

## 生产执行（第 4 模块，9 张）

| 菜单 | reportType | 真源 |
|------|------------|------|
| 工单查询 | `wo_query` | WorkOrder 头表查询 |
| 工单状态跟踪 | `wo_tracking` | WorkOrder：已完/未完/进度%/逾期 |
| 物料耗用明细 | `wo_material_usage` | ProductionPicking + Item（已领料）一行一物料；禁止 MaterialBinding feeding |
| 工时报工明细 | `wo_labor_detail` | ReportingRecord；禁止把内部 id 当报工单号 |
| 委外工单查询 | `outsource_query` | OutsourceWorkOrder |
| 委外发料对账 | `outsource_recon` | OutsourceMaterialIssue + Return |
| 报废不良分析 | `scrap_analysis` | DefectRecord 按原因汇总 + 次数占比 |
| 直通率分析 | `first_pass_yield` / `_work_order` / `_rty` | FirstPassYieldService；分段切换视图 |
| 生产延期预警 | `production-delay-warning` | 仅 released/in_progress 且计划完工日已过 |

未进菜单的工序进度/效率等不建。进度用 `reportPercent` 文本，逾期用 `reportOverdueText`。

## 质量管理（第 5 模块，6 张）

不合格品台账挂在质量管理业务菜单，不在报表下。未进菜单的 Pareto / analysis 不建。

| 菜单 | reportType | 真源 |
|------|------------|------|
| 来料检验统计 | `incoming_pass_rate` | IncomingInspection；数量只取单据字段 |
| 过程检验统计 | `process_pass_rate` | ProcessInspection |
| 成品检验统计 | `final_pass_rate` | FinishedGoodsInspection |
| 质量异常跟踪 | `quality_exception` | QualityException；**无业务单号**，禁止 `QE-{id}` |
| 不合格品汇总 | `nonconforming_summary` | DefectRecord.`code`（真编码） |
| 合格率趋势 | `quality_rate_trend` | 三阶段按月数量 + 合格率（0–100） |

合格率用 `reportPercent` 文本。趋势列名用来料/过程/成品，不用 IQC/IPQC/FQC。

## 设备运维（第 6 模块，15 张）

设备 7 张走 `ReportService.get_equipment_report`。模具/工装 8 张走既有 mold/tool 报表 API（领域真源，不另造 ReportService 双路径）。

| 菜单 | reportType | 真源 |
|------|------------|------|
| 设备保养明细 | `equip_maint_detail` → `maint_detail` | MaintenanceExecution |
| 设备保养计划 | `equip_maint_plan` → `maint_plan` | MaintenancePlan + 最近执行日 |
| 设备故障分析 | `failure_analysis` → `fault_analysis` | EquipmentFault 按设备+类型 + 占比 |
| 设备状态日志 | `equip_status_log` → `status_log` | EquipmentStatusMonitor |
| 点检汇总 | `spot_check_summary` | EquipmentSpotCheck；完成率 0–100 |
| 巡检汇总 | `route_patrol_summary` | EquipmentRoutePatrol；完成率 0–100 |
| MTTR/MTBF | `mttr_mtbf_summary` | Fault + Repair |
| 模具试模/保养预警/借还/维修 | mold-* | moldReportsApi |
| 工装校准/保养预警/借还/维修 | tool-* | toolReportsApi |

完成率用 `reportPercent`。禁止保养列复制图标。点检/巡检用合计行，不要指标卡冒充看板。

## 仓储管理（第 7 模块，6 张）

| 菜单 | reportType | 真源 |
|------|------------|------|
| 库存汇总 | `inventory_summary` | 批次按物料+仓汇总 |
| 库存台账 | `inventory_ledger` | 出入库流水 |
| 呆滞库存 | `slow_moving` | 库龄 |
| FIFO 例外审计 | `fifo_exception` | 出库批与应先出批 |
| 盘点历史 | `stocktaking_history` → `stocktaking` | Stocktaking + Item **一行一物料** |
| 调拨跟踪 | `transfer_tracking` → `transfer` | InventoryTransfer + Item **一行一物料** |

禁止 `copyableCodeColumn`。状态走 `reportDocumentStatusText`。

## 绩效管理（第 8 模块，2 张）

| 菜单 | reportType | 真源 |
|------|------------|------|
| 员工效率排行 | `employee-efficiency-ranking` | 报工按人汇总 |
| 计件工资汇总 | `piece-rate-salary-summary` | 绩效汇总金额 |

状态汉字，不要 Tag。物流 / 售后无报表菜单，不建。

## 改报表工作流

```
- [ ] 1. 壳：KuaizhizaoReport；期间/列筛选由 UniReport 通用能力提供
- [ ] 2. 明细？→ 后端 join 行项目；禁止只出头表当「明细表」
- [ ] 3. 列：无 Tag/Progress/copyable/copyableCodeColumn；状态无 valueEnum.status。单号靠 UniReport `skipLinkedDocumentLink`，页面不设 copyable 不够
- [ ] 4. 后端 .values / 聚合与 dataIndex 对齐；导出同一查询
- [ ] 5. 新 key 进 `zh-CN`（遵循 `.cursor/rules/i18n-zh-cn-only.mdc`，仅用户明确要求时同步其余语种）
- [ ] 6. bump columnPersistenceId
```

## 自检

- 销售 / 计划 / 采购 / 生产报表页无 `Tag` / `Progress` / `StatusTag` / `copyable: true` / `copyableCodeColumn`
- UniReport `stripReportCopyable` 仍含 `skipLinkedDocumentLink: true`（页面不设 copyable **不够**，UniTable 会给 `*_code` 自动挂蓝字+复制）
- 业务单据列表复制与徽章未改
- 无「职员」「销汇总」；人列「销售人员」
- `zh-CN` 无缺 key；不露出内部 id
- 计划：`plan_code` 为需求编号，不是 `D-ITEM-{id}`；状态无「未知」
- 生产：报工明细无内部 id 列；延期预警筛选只有 released/in_progress
- 质量：无 `QE-` 冒充单号；无 `valueType: 'percent'`；检验数量不按状态猜
- 设备：保养明细/计划字段与后端 `maint_code` / `plan_no` 对齐；完成率 0–100
- 仓储：盘点/调拨一行一物料；无 `copyableCodeColumn`
