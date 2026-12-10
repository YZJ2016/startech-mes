---
name: new-document-page
description: >-
  Checklist for creating or finishing a new RiverEdge PC 业务单据 page (list +
  FormModal + detail drawer + toolbar). Use when scaffolding 新单据页 / 订单评审式
  页面, or when a new list shows missing audit names, wrong column order,
  select-opens-drawer, pending shown as fail, missing batch/export/print/push,
  or toolbar create label is bare「新建」instead of「新建XXX」.
  Complements unitable-list, detail-drawer, document-fields, and form-modal
  contracts.
disable-model-invocation: false
---

# 新建业务单据页（唯一入口清单）

做**新单据页**或收口「一页几十处不规范」时，**先读本 Skill 再写代码**。  
本页不另起第二套布局/权限/时区规则；细则链到既有契约。

> **血泪**：订单评审首版曾同时踩：审计空名、`project_name` 排到倒数、选中开抽屉、评审中无「评审」、`pending` 显示成「不通过」、徽章列过宽。下列清单全部来自那页，**交页前逐条勾**。

## 必读依赖（按顺序）

| 主题 | Skill / 真源 |
|------|----------------|
| 列表列宽 / 徽章 / expandable | [UniTable 列表](../../../docs/03.design/contracts/pc-ui/unitable-list.md) |
| 列表字段补全与审计叠列 | [单据字段](../../../docs/03.design/contracts/pc-ui/document-fields.md) |
| 列序 | `GLOBAL_DOC_LIST_FIELD_RANK` + `alignProColumns`（`documentFieldAlignment.ts`） |
| 详情抽屉 | [业务单据抽屉](../../../docs/03.design/contracts/pc-ui/document-detail-drawer.md) |
| FormModal + 栅格提示框 / 明细表 | [FormModal 契约](../../../docs/03.design/contracts/pc-ui/form-modal.md) |
| 权限 | [权限契约](../../../docs/03.design/contracts/core/permission-contract.md)和[职责分工](../../../docs/03.design/contracts/core/permission-responsibility.md) |
| 时区 | [时区契约](../../../docs/03.design/contracts/core/timezone-contract.md) |
| 行缓存 | [UniTable 列表](../../../docs/03.design/contracts/pc-ui/unitable-list.md)「行缓存」 |
| 审计人名 | `apps/common/audit_actor.py`（`apply_create_audit` / `apply_update_audit` / `_audit_update_kwargs`） |

样板优先抄：**报价单** `sales-management/quotations`、**销售合同** `sales-contracts`（工具栏/下推/批量/导出/打印）。  
订单评审试点目录：`sales-management/sales-reviews/`（含 `ReviewModal` / `DeptOpinionsPanel`）。

### 主数据 / 设置类列表（非流程单据）

无详情抽屉、无审核时仍须 **UniTable 标准壳**，试点：**收支类别设置** `finance-management/finance-misc-categories`、**固定资产类别** `kuaicaiwu/fixed-assets/masters`。

```
- [ ] permissionResource 与 manifest 模块一致
- [ ] showCreateButton + createButtonText 为「新建XXX」（勿裸「新建」）
- [ ] enableRowSelection + selectedRowKeys + onTableDataChange 写 tableRowsRef（禁止 request 写行缓存）
- [ ] showDeleteButton + onDelete 批量删除（按 canDelete 门控）
- [ ] toolBarActionsAfterDelete：UniBatchMenuButton（启用/停用等业务批量）
- [ ] 操作列 fixed right：rowActionKind update/delete + Popconfirm（按 canUpdate/canDelete 门控）
- [ ] 视图切换/收入支出等分段：ThemedSegmented + beforeSearchButtons（与客户池同一行，勿表上单独一行）
- [ ] columnPersistenceId bump；改列后勿忘
```

---

## 后端（漏人名 = 列表「-」）

### 头表 + 明细行（硬门禁，与付款申请 864/865、其他费用 867/868 同构）

```
- [ ] A. 自动单号：code_rule_pages + code_rule_entity_models + **存量租户补种迁移**（INSERT core_code_rules，参照 864/867）；禁止只改配置不补库
- [ ] B. **头表与行表分别对照 BaseModel**：行表也要 created_at / updated_at / created_by / created_by_name / updated_by / updated_by_name（参照 865/868）；建表 SQL 只有业务列不够
- [ ] C. 交页前：aerich upgrade 跑通 + **新建保存一条（含至少一行明细）** 联调，禁止只测列表不保存
```

```
- [ ] 1. **头表与行表**均含 created_by / created_by_name / updated_by / updated_by_name（继承 BaseModel 则迁移列必须齐全，见上 A/B）
- [ ] 2. create：apply_create_audit(...)，禁止只写 created_by=id
- [ ] 3. update / 状态流转 / soft-delete / filter().update：必须带 updated_by_name
       （用 apply_update_audit，或 **_audit_update_kwargs(user)）
- [ ] 4. ListItem schema **必须**返回 created_by_name / updated_by_name（与详情一致）
- [ ] 5. 禁止 list API 再 join 用户表 enrich 姓名
- [ ] 6. 历史空名：一次性迁移回填（*audit_operator_backfill*）——**写完迁移必须 aerich upgrade 跑通**，
       不能只留文件；交页前用 SQL/列表抽一条验证 name 非空
- [ ] 7. 业务时刻用 resolve_business_datetime / 站点日历日真源；权限码进 manifest 并同步
- [ ] 8. 若有「下达后 seed 部门/节点行」：seed 的 result 用 pending（或等价未答态），
       聚合/完成判断用 result__not="pending"；**禁止**把 pending 当 fail
```

列表叠列只读 `updated_by_name`（无则回落 `created_by_name`）。**ID 有、name 空 → 界面就是「-」**，不是前端坏了。

---

## 前端列表（UniTable）

```
- [ ] 1. permissionResource={app:module}（与 manifest 一致；勿只靠 pathname 解析）
- [ ] 2. enableRowSelection + selectedRowKeys；onTableDataChange 写 tableRowsRef（禁止在 request 里写）
- [ ] 3. 主标识：客户/伙伴名 primary + 单号 secondary；...UNI_TABLE_STACKED_PRIMARY_COLUMN_DEFAULTS
- [ ] 4. 仅 ...buildDocumentAuditColumns(t) —— **禁止**再单独加 created_at / updated_at 列
- [ ] 5. 状态：StatusTag + key:'lifecycle' + fixed:'right'；类型/紧急度/风险：MarkerTag filled
- [ ] 6. alignProColumns(cols, GLOBAL_DOC_LIST_FIELD_RANK)；新字段只改 rank map 同段位
- [ ] 7. **常识列序自检**（见下「列序血泪」）：识别字段靠前，勿扔进 75+ 偶发段
- [ ] 8. 列宽：项目名等识别文本给足 width（如 200）；徽章窄列 width=minWidth + uniTableKeepWidth + resizable:false
- [ ] 9. 详情：**只**操作列「详情」打开；单号/行点击/选中不得开抽屉
- [ ] 10. 状态门控主操作在操作列（下达/提交/评审…）：rowActionKind + 必要时 rowActionLabelKeep
- [ ] 11. 工具栏：`showCreateButton` + **`createButtonText={t('…createButton')}` 文案必须是「新建XXX」**（如「新建委托单」「新建销售订单」），**禁止**裸 `t('common.create')` / 只写「新建」；(+pull) → UniPushToolbarButton → 删除 → UniAuditBatchMenuButton → 业务批量 → 打印；右侧导出
- [ ] 11b. FormModal 标题同步「新建XXX」/「编辑XXX」，禁止 Modal 也用裸「新建」「编辑」
- [ ] 12. showExportButton / onExport；打印走 useKuaizhizaoPrintModal + print 路由
- [ ] 13. bump columnPersistenceId（改列序/叠列/列宽后必做 *-rank-vN）
```

### 列序血泪（必须写进 GLOBAL map，禁止页面另排）

| 字段语义 | 正确段位（示例） | 禁止 |
|----------|------------------|------|
| 单号 / 主叠列 | 10 | — |
| 客户名（非叠时） | 15 | — |
| **项目名称** `project_name` | **16**（紧跟客户） | 扔到 80「偶发/关联」段 → 排成倒数第二业务列 |
| 紧急度 / 风险等级 | 20–22（类型/标记段） | 当宽文本列乱撑 |
| 金额 | 30–34 | — |
| 交期等业务日 | 60+ | — |
| 销售员 | 75 | — |
| 更新时间叠列 | 92（`buildDocumentAuditColumns`） | 再开 created_at 列 |
| 状态 / 操作 | lifecycle 右固定 → action | — |

改 rank 后 **bump `columnPersistenceId`**，否则浏览器旧列宽缓存会盖住修复。

### 状态门控操作（评审/审批类单据）

| 状态 | 操作列应收 | 打开方式 |
|------|------------|----------|
| draft / rejected | 「下达评审」等 submit | 直接调 API 或确认框 |
| **reviewing** | **「评审」**（approve） | **打开评审 Modal**，勿只有「详情」 |
| passed 等 | 按域：下推等走工具栏/能力 | — |

详情抽屉可保留协作区；列表主路径必须能点「评审」进 Modal。部门意见 UI **详情与 Modal 共用同一面板组件**（防双份逻辑漂移）。

**评审 Modal 结构（上详情、下意见）**：

1. 基本信息（客户/项目/交期/金额/紧急度/风险/销售员等）
2. 评审明细表（物料/数量/单价/金额）
3. 各部门意见面板（`SalesReviewDeptOpinionsPanel`）

禁止 Modal 里只有意见表单、看不到审什么。宽度建议 ≥960，`styles.body` 可滚动。

### Seed 未答态 vs 已提交（显示「不通过」血泪）

后端下达常会 **seed** 各部门 `result="pending"` 行。

| 错 | 对 |
|----|----|
| `if (existing)` 就当已评审 | 仅 `result === 'pass' \|\| result === 'fail'` 算已答 |
| `result !== 'pass'` → 显示「不通过」 | pending → 待填表单或「待评审」文案；勿进 Descriptions 已答态 |
| `canSubmit = !existing` | `canSubmit = !isAnswered`（pending 仍可提交） |

默认表单结果用 **pass**；fail 才强制填意见。

---

## FormModal / 详情抽屉

```
- [ ] FormModal：有明细则 grid={false}；表头 Row/Col；明细在 Row 外；grid 内 Alert 必须 FormModalGridBlock（form-modal 契约）
- [ ] 备注等通用字段：`label={t('common.remark')}`；**禁止** `common.remarks`（无此 key，界面露原文）
- [ ] 详情：单一 DetailDrawerTemplate、HALF_WIDTH、alignDescriptionColumns + GLOBAL_DOC_DETAIL_BASIC_FIELD_RANK
- [ ] 详情 extra：工作流/打印按契约；失败 Result+重试，勿 onClose 甩抽屉
- [ ] 多部门/多节点协作：抽共享 Panel；Modal 与抽屉同一套校验与提交 API
```

---

## 交页自检（必须亲手过一遍）

1. **新建或下达一条**：列表「更新时间」上行是**人名**、下行是时间；库里 `*_by_name` 非空。
2. 若写了 backfill 迁移：**本机已 `aerich upgrade`**，旧单刷新后也有人名。
3. 列序常识：项目名称在客户后、紧急度前；不是金额/销售员后面。
4. 徽章列（紧急度/风险）明显窄于项目名称；项目名不被 `...` 裁得只剩半截（宽屏）。
5. 勾选行 ≠ 开抽屉；点「详情」才开。
6. **评审中**操作列有「评审」→ Modal；未操作时各部门不是「不通过」。
7. 权限码 create/read/update/delete/submit/approve/reject/export/print/execute… 与按钮一致。
8. 未引入间隔号「·」、未手写第二套时区/权限/scroll.x；行缓存不在 `request` 里写。
9. FormModal/抽屉无裸露 i18n key（尤其备注用 `common.remark`）。

## 反例总表（订单评审曾踩）

| 错 | 对 |
|----|----|
| create 只写 `created_by=id` | `apply_create_audit` |
| `filter().update` 只改 status | 带上 `updated_by` + `updated_by_name` |
| ListItem 无 `*_by_name` | schema + list 映射带回 |
| 迁移写了不跑 | `aerich upgrade` + 抽查 SQL |
| `project_name: 80` | `project_name: 16`（跟客户） |
| 单号 onClick / 选中开详情 | 仅操作列「详情」 |
| 评审中只有「详情」 | 操作列「评审」→ ReviewModal（上半单头+明细，下半部门意见） |
| Modal 只有意见表单 | 先展示基本信息与明细，再填部门意见 |
| pending 当已答且显示不通过 | pending = 可提交；已答仅 pass/fail |
| 再建一列 `created_at` | 只用 `buildDocumentAuditColumns` |
| 不传 `permissionResource` | UniTable 导出/删除被二次门控藏掉 |
| 徽章列无 keepWidth / 项目名无 width | 窄列定宽；识别列给足宽度并 bump persistence |
