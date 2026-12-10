---
name: kuaioa
description: >-
  RiverEdge PC 轻办公 (kuaioa) 页面建设契约：列表壳、审批单据、审计人名、工作台。
  Use when creating or editing kuaioa pages, fixing 更新时间人名-/审批按钮/ComingSoon,
  or scaffolding 请假/公告/用章/制造协同/办公中心.
disable-model-invocation: false
---

# 轻办公 (kuaioa) 页面建设

新建轻办公页或治理列表时，按场景读取 [UniTable 列表](../../../docs/03.design/contracts/pc-ui/unitable-list.md)、[业务单据抽屉](../../../docs/03.design/contracts/pc-ui/document-detail-drawer.md)或[基础资料抽屉](../../../docs/03.design/contracts/pc-ui/master-data-detail-drawer.md)。

**样板**：`apps/kuaioa/pages/approval/form-requests`（审批 lifecycle）、`apps/kuaioa/components/KuaioaCrudListPage.tsx`（唯一列表壳）。

---

## 唯一路径

| 关注点 | 真源 | 禁止 |
|--------|------|------|
| 列表壳 | `KuaioaCrudListPage` + `oaListPresentation.tsx` | 页面自建 ProTable/手排 columns |
| 列序 | `GLOBAL_DOC_LIST_FIELD_RANK` + `alignProColumns` | 页面 `columns.sort` |
| 审计叠列 | 壳内 `buildDocumentAuditColumns`（默认开） | 页面再开 `created_at` 列 |
| 行缓存 | 壳内 `onTableDataChange` | `request` 内写 `tableRowsRef` |
| 证照到期筛选 | 壳 `expiringListFn` + URL `?scope=expiring`；分段走 UniTable `beforeSearchButtons`（模糊搜索前）+ `ThemedSegmented` `size="medium"` | 页面自建 Tab；分段单独占一行；`size="small"` |
| 审批操作 | 壳 `auditWorkflow` → `UniWorkflowActions` | 手写 submit/revoke 链按钮 |
| 流程态 | `statusPresentation="lifecycle"` + StatusTag 右固定 | 台账态用 lifecycle |
| 台账态 | `statusPresentation="marker"` + MarkerTag | 状态用 solid Tag |
| 详情抽屉 | `KuaioaDetailDrawer`：`approval`=HALF_WIDTH，`master`=STANDARD_WIDTH | 页面另写 Drawer |
| 审批引擎 | `manifest.audit` + `approval_helper` + `uni_audit_handlers` | 第二套审批 |
| 审计人名 | `apply_create_audit` / `await touch_updated(row, user\|user_id)` | 只写 `created_by=id` |
| 业务时刻 | `parse_business_datetime` / `resolve_business_datetime` | `datetime.now()` 落库 |
| Modal | `KuaioaCrudListPage` → `FormModalTemplate`：无明细 `grid` + **ProForm 字段**（`ProFormText` 等）`colProps span:12` + `MODAL_CONFIG.STANDARD_WIDTH`；textarea/file 用 `span:24`；有 Table / Puck 画布时 `modalGrid={false}` + 手写 `Row`/`Col`，Table/Puck 在 Row 外 | 裸 `Modal`；antd `Form.Item` 冒充 grid（colProps 不进 Col，会挤成一行/四列）；`grid` 里塞 Table 或 Puck |
| 日期表单 | `fields.type='date'|'datetime'` → 壳内 DatePicker；提交走 `mapOaFormValuesToPayload` | Modal 里裸 `<Input />` |
| 主数据下拉 | 人/部门/工序：`OaLookupField` + ProForm `colProps`；物料/客户/供应商不是 ProForm 字段，须作为 grid **直接 children** 包 `FormModalGridBlock`（与 Alert 出格同一机制） | 客户物料用手写 Input；`Form.Item colProps` 冒充栅格；`FormModalGridBlock` 包在自定义组件里面（Row 看不到 Col） |
| 审批状态 i18n | `utils/oaFormEnums.ts` → `buildOaApprovalStatusEnum(t)` | 页面手写 `STATUS_ENUM` 中文 |
| 详情审批 | 壳 `auditWorkflow` 时抽屉 `extra` 挂 `UniWorkflowActions` | 只能列表行审批 |
| 深链详情 | URL `?id=` → 壳自动开详情抽屉 | 独立详情路由 |
| 二次操作 | `extraActions.deferSuccess` + 业务 Modal（如资产领用） | `window.prompt` |
| 办公中心 | [模块中心契约](../../../docs/03.design/contracts/pc-ui/module-center.md) | `ListPageTemplate` + 裸 Statistic/Card |

---

## 后端（血泪：更新时间列显示「-」）

列表「更新时间」叠列只读 `updated_by_name`（无则回落 `created_by_name`）。**ID 有、name 空 → 界面就是「-」**。

```
- [ ] 1. 表含 created_by / created_by_name / updated_by / updated_by_name（BaseModel + 迁移 533）
- [ ] 2. 创建：apply_create_audit(payload, user) 或 apply_create_audit_by_user_id(payload, user_id)
- [ ] 3. 更新/提交/撤销/审批回调：await touch_updated(row, user) 或 await touch_updated(row, user_id)
       touch_updated 对 int 会查 core_users 写 updated_by_name
- [ ] 4. 审批回调 apply_*_decision 必须 await touch_updated，禁止只改 status
- [ ] 5. list API 经 model_to_dict 带回 *_by_name；禁止 list 再 join 用户表 enrich
- [ ] 6. 历史空名：新表迁移带四字段；存量用 kuaioa_audit_operator_backfill 模式迁移
- [ ] 7. manifest.audit 登记 node_key；uni_audit_handlers 注册 dispatch
- [ ] 8. 权限码 submit|approve|reject|revoke 与 manifest 一致
```

### 反例（已踩坑）

| 错 | 对 |
|----|-----|
| `created_by=user.id` 无 name | `apply_create_audit` |
| `touch_updated(row, user_id)` 同步且只写 ID | `await touch_updated`（async 查用户写 name） |
| 审批通过 `apply_*_decision` 只改 status | 同时 `await touch_updated(row, user_id)` |
| 手写 submit/revoke 按钮 | `auditWorkflow` + `UniWorkflowActions` |
| 无 `buildDocumentAuditColumns` | 壳默认 `showAuditColumns` |
| 审批单用 marker 态 | `statusPresentation="lifecycle"` |

---

## 前端新页 checklist

```
- [ ] 1. 仅用 KuaioaCrudListPage；permissionResource 由壳传入 resource
- [ ] 2. 审批单：statusPresentation="lifecycle" + auditWorkflow + detailVariant="approval" + getDetailFn
- [ ] 3. 台账：statusPresentation="marker" + detailVariant="master"
- [ ] 4. 日期列 fields.type='date'|'datetime'（壳走 formatDateBySiteSetting；Modal 用 DatePicker）
- [ ] 4b. 审批状态用 buildOaApprovalStatusEnum(t)，禁止页面 STATUS_ENUM
- [ ] 4c. 单文件用 fields.type='file' + OaSingleFileField（file_uuid）
- [ ] 4d. 新建/编辑走壳 FormModalTemplate 双列；自定义 body 字段带 colProps；有 Table / Puck 画布关 grid
- [ ] 4e. 人/物料/客户/供应商/部门/工序用 OaLookupField，禁止手输
- [ ] 5. 类型列进 TYPE_MARKER_FIELDS 或 select options（MarkerTag）
- [ ] 6. columnPersistenceId bump（改列后 *-list-v2）
- [ ] 7. 操作列仅「详情」开抽屉；单号/选中不得开抽屉
- [ ] 8. i18n app.kuaioa.*；禁止间隔号「·」
- [ ] 9. 新单号字段写入 GLOBAL_DOC_LIST_FIELD_RANK 同段位（request_code 等）
```

### auditWorkflow 示例

```tsx
auditWorkflow={{
  entityType: 'kuaioa_leave',
  resourcePrefix: 'kuaioa:leave',
  auditNodeKey: 'kuaioa_leave',
  entityNameKey: 'app.kuaioa.leave.entityName',
}}
```

---

## 新审批单据后端路径

1. `models/*.py` 继承 `core.models.base.BaseModel`
2. `schemas/*.py` Create/Update
3. `KuaioaApprovalDocService` + `KuaioaApprovalDocConfig`（见 `kuaioa_approval_doc_service.py`）
4. `api/*.py` + `require_access("kuaioa.xxx", action, required_permissions=[...])`
5. `manifest.audit` + `approval_helper` 常量
6. `uni_audit_handlers.py` 注册 + `apply_*_decision`
7. 迁移建表（含审计四字段）；`orm_models.py` 注册

公告类无审批：`publish` 动作 + `MessageService` 站内信，不进 audit 引擎。

### 自定义审批申请字段（fields_schema）

```
- [ ] 审批模板页：OaFormSchemaPuckEditor（@measured/puck，与看板同一库）写入画布；保存 flatten 为 fields_schema 数组
- [ ] 存量模板仍是字段数组：打开时 fieldsSchemaToPuckData 迁入画布
- [ ] 自定义申请页：选 template_id → OaDynamicFormFields 渲染 form_data（读 flatten 后的数组）
- [ ] 类型：text/textarea/number/date/datetime/switch/select/user/department/file
- [ ] user 存 { id, name }；department 存部门名；file 存 file_uuid（OaSingleFileField）
- [ ] 提交 payload：mapFormValuesToPayload 拆出 form_data
- [ ] 详情：renderDetailExtra 展示 form_data 只读
- [ ] 后端：normalize_fields_schema + validate_form_data（create/update/submit）
- [ ] 禁止手写 JSON textarea；禁止再写 OaFieldsSchemaEditor 表格当第二套编辑器
- [ ] 禁止当无代码平台：不动态建表、不按模板绑独立审核节点、不替换请假/用章
```

组件：`utils/oaFormSchema.ts`、`puck/config.tsx`、`OaFormSchemaPuckEditor`、`OaDynamicFormFields`、`FormRequestModalBody`。

---

## 菜单范围（禁止 ComingSoon 占位上线）

Phase 1 已交付的才进 `manifest.json` 菜单；**未规划短期做的模块不要挂菜单 + ComingSoon**。

| 状态 | 模块 |
|------|------|
| 已交付 | 办公中心、审批模板/自定义申请、制造协同三单、请假/公告/用章、**费用报销单**、人事培训/上岗证、证照、固定资产、**员工档案/入离职明细**、**月度考勤（含导出与入离职提示）**、**生活费预支/奖励/工资结算（含导入/产线分摊/最低工资提示）/生活费发放表**、**节日福利/年度统计/个人工资明细**、**岗位补贴/最低工资**、**技能管理、车间计薪**（自快制造迁入） |
| 分期中 | 权限码彻底收口（`kuaioa:payroll:export` 等待角色同步） |
| 暂缓/不做 | 会议管理、车辆管理、手机工作台 |

**与快制造边界**：假期/班次/班次排班/工作日历留在快制造「排班管理」；技能与计薪菜单只在轻办公人事挂入口。旧 URL `/apps/kuaizhizao/performance/{skills|…}` 重定向到 `/apps/kuaioa/hr/…`。

从 manifest 移除后须同步：前后端 manifest、前端 `index.tsx` 路由、permissions 数组。

---

## 高价值补充（优先于新模块）

| 项 | 说明 | 状态 |
|----|------|------|
| 工作台布局 | 指标卡 + 快捷入口 + 事项瀑布流，走[模块中心契约](../../../docs/03.design/contracts/pc-ui/module-center.md) | 已做 |
| 工作台证照到期 | 聚合 `licenses/expiring` + `work-licenses/expiring` | 已做 |
| 工作台待办跳转 | 待审总数 → `/personal/tasks`；我提交的 → 实体列表 | 已做 |
| 证照列表到期筛选 | 列表页 `expiringListFn` + `?scope=expiring` | 已做 |
| 审批待办深链 | 工作台点单条 → `buildKuaioaDocListUrl` + `?id=` 开抽屉 | 已做 |
| 制造协同来源单号链 | source_doc_no 跳转快制造单据 | 待做 |

---

## 一期建设清单（Phase 1）

```
- [ ] 后端：models + 迁移含审计四字段 + orm_models 注册
- [ ] 后端：KuaioaApprovalDocService 或台账 Service + apply_*_decision
- [ ] 后端：manifest permissions + audit + uni_audit_handlers
- [ ] 前端：KuaioaCrudListPage 页，禁止 ComingSoon 占位上线
- [ ] 前端：manifest 菜单 + index 路由 + 默认 workbench
- [ ] 前端：i18n app.kuaioa.* + columnPersistenceId *-list-v2
- [ ] 公告：publish 权限 + extraActions，不走 audit 引擎
- [ ] 交页：新建/提交/审批后更新时间列人名非「-」
```

### 新模块文件对照

| 模块 | 后端 service | API prefix | 前端 pages |
|------|-------------|------------|------------|
| 办公中心 | workbench_service | /workbench | pages/workbench |
| 请假 | leave_service | /leave | pages/hr/leave |
| 公告 | announcement_service | /announcements | pages/admin/announcements |
| 用章 | seal_service | /seal | pages/admin/seal |
| 特价/让步/偏离 | collaboration_service | /collaboration/* | pages/collaboration/* |

---

## 交页自检

1. 新建一条 → 列表更新时间上行是人名、下行是时间
2. 提交/审批后再刷新 → updated_by_name 为操作人而非 `-`
3. 审批单操作列有 UniWorkflowActions，无重复 submit 链
4. 详情仅操作列「详情」打开
5. `python scripts/scan_permission_bypass.py --fail-on high` 通过
