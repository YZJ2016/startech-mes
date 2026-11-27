---
name: kuaicaiwu
description: >-
  RiverEdge PC 快财务 (kuaicaiwu) 轻管理会计建设契约：往来、票据、核销、账龄、税务。
  Use when creating or editing kuaicaiwu pages (应收/应付/票据台账/核销/成本/总账/税务管理),
  fixing 关联单据详情跳转 / 账龄钻取 query / 票据状态机 / 收付款退款 / 票据关联 / 进项认证,
  or changing FinanceNoteService / NOTE_PAYMENT_METHOD / settlement_type refund /
  require_kuaicaiwu_module_access.
disable-model-invocation: false
---

# 快财务 (kuaicaiwu) 建设契约

轻管理会计 PC 端：往来、票据、核销、成本、总账。试点参照财务工作台 + 应收列表 + 票据台账。

## 唯一路径

| 关注点 | 真源 | 禁止 |
|---|---|---|
| 关联单据 | `useLinkedDocumentDetail().openLinkedDocumentDetail` | 详情里 `message.info`；`navigate` 到列表再弹抽屉 |
| 账龄钻取 | URL query：`aging_bucket` / `overdue_only` | 面板跳转不带 query；列表 `request` 写行缓存 |
| 账簿辅助核算 | 主数据/部门 `Select` 远程选项 | 客户/供应商/部门裸 `InputNumber` ID |
| 票据类型 | `FinanceNoteService` `_BILL_TYPES` + 前端 `getNoteBillTypeSelectOptions` | 页面另写票种枚举；前后端不一致 |
| 票据收付款 | `NOTE_PAYMENT_METHOD`（存值「票据」）+ 参考号/关联票据 | 拆「支票」「承兑汇票」两套方式；只选方式不落票号或台账 |
| 收付款退款 | `settlement_type=refund` 独立菜单 `receipt-refund` / `payment-refund`；原单 `refund_execution_status` | 单一「退款单」混客户供应商；普通收/付款列表展示 refund 行 |
| 收付款关联票据 | 选 `note_id` 后 `linkAcceptanceNoteAfterVoucherCreate` 写 `receipt_id`/`payment_id` | 创建第二张票；关联失败须 toast 提示；取单预览漏写客户/供应商 id |
| 列表权限 | `useResourcePermissions('kuaicaiwu:…')` | 直接 `hasPermission` 门控按钮 |
| 列表壳标题 | 路由/标签页名称；`ListPageTemplate` **不传** `title`/`extra` | 页面内重复渲染与 Tab 同名的标题 |
| 设置/主数据列表壳 | `permissionResource` + 新建 + 多选 + 批量删除/UniBatchMenuButton + 操作列 `rowActionKind`；分段放 `beforeSearchButtons` | 只有表格无工具栏；表上单独一行 Segmented；操作列裸文案链 |
| 下拉快速新建 | `UniDropdown` + `quickCreate` + 嵌套 `QuickCreateModal`（`MODAL_NESTED_ABOVE_PARENT_OFFSET`）；参照 `MaterialUnitQuickSelect` / 固定资产类别 | Select 自写 `popupRender` + 裸 Modal + 蓝色 link 按钮 |
| 路由权限 | `require_kuaicaiwu_module_access(module)` | `_resolve_action_by_request` 旁路 |

## 票据状态机

**应收**（初始 `held`）：`endorse` → `endorsed`；`discount` → `discounted`；`collect` → `collected`；`dishonor` → `dishonored`

**应付**（初始 `issued`）：`honor` → `honored`；`dishonor` → `dishonored`

动作 API：`PUT /notes-receivable/{id}/action` 或 `/notes-payable/{id}/action`，权限走 `update`。

## 账龄与到期筛选

- 应收/应付：`?aging_bucket=31_60`、`?overdue_only=true`
- 票据：`?expiring_within_days=30`（工作台 KPI/待办跳转）

## 税务管理（tax-management）

- 权限：`useResourcePermissions('kuaicaiwu:tax')`；设置/认证/计提用 `canUpdate`，打印用 `canExport`
- 列表/台账页：`ListPageTemplate` 无 `title`；工具栏用 `toolbarExtra` 或 `UniTable.toolBarRender`
- 进项认证：状态变更走 `taxService` API，禁止页面直改 `verification_status`
- 应交增值税：属期控件放 `toolbarExtra`；打印独立预览页，禁止 `window.print()` 整页

## 自检

- 改列表/下推前：确认 `request` 未写 `tableRowsRef`
- 改票据前：状态变更是否只走后端 `apply_action`
- 改 manifest 权限后：权限同步
- 提交前：`scan_permission_bypass.py --fail-on high`；涉及时区则跑 `scan_timezone_contract.py`
