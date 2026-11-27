---
name: document-fields
description: >-
  Standard for B-side document (单据) field completion and column ordering across
  RiverEdge. Use when building or editing any 单据 list page (ProTable columns) or
  detail page (Descriptions), when ordering columns, when reducing horizontal
  scroll with stacked cells (创建人/创建时间 stacked, 物料名/编码 stacked), or when
  completing common audit fields (created_at/created_by/updated_at/updated_by/
  deleted_at/deleted_by and *_by_name display). For list column width, scroll.x,
  StatusTag/MarkerTag, expandable, and same-type doc alignment use unitable-list
  skill instead. Applies to kuaizhizao and haoligo.
disable-model-invocation: true
---

# 单据字段补全与排序规范

Make every 单据 (order/document) list and detail page feel consistent: same field goes to the same place, system fields on the right, stacked cells instead of horizontal scroll. Documents differ in business meaning, so tiers are a skeleton, not a straitjacket — keep domain columns in their tier, don't invent new orderings.

**列宽、scroll.x、徽章（StatusTag solid / MarkerTag filled）、expandable、同类单据对齐** → 见 [unitable-list](../unitable-list/SKILL.md)（必读，勿在本 Skill 里另起宽度/徽章规则）。
**详情抽屉**：业务单据 → [detail-drawer](../detail-drawer/SKILL.md)；基础资料 → [master-data-detail-drawer](../master-data-detail-drawer/SKILL.md)。

Canonical reference implementation (sales module, copy this pattern):
- Ordering util: `riveredge-frontend/src/apps/kuaizhizao/pages/sales-management/shared/documentFieldAlignment.ts` (`alignProColumns`, `alignDescriptionColumns`, `SALES_DOC_LIST_FIELD_RANK`, `GLOBAL_DOC_DETAIL_BASIC_FIELD_RANK`).
- Stacked cell: `riveredge-frontend/src/components/uni-table/stackedPrimaryColumn.tsx` (`UniTableStackedPrimaryCell`, `MaterialStackedCell`, `UNI_TABLE_STACKED_PRIMARY_COLUMN_DEFAULTS`).

## Workflow

When creating or editing a 单据 list/detail page:

```
- [ ] 1. Define columns with domain fields in their rank tier (see tables below)
- [ ] 2. Stack primary + secondary (主体名/单号, 物料名/编码, 创建人/创建时间, 更新人/更新时间)
- [ ] 3. Wrap the final array in alignProColumns(cols, RANK) so order is enforced, not hand-sorted
- [ ] 4. Fix 主标识列 left, 生命周期/状态 + 操作列 right; system fields near right（宽度/徽章/expandable 按 unitable-list）
- [ ] 5. Ensure backend model + schema expose the common audit fields (created/updated/deleted + *_by_name)
```

Never hand-sort with `columns.sort(...)`. Order is data: assign a rank and let `alignProColumns` sort. This mirrors the app menu rule — one ordering source, no second sort pass.

## List page column order (left → right)

Rank tiers (lower = further left). Keep domain columns inside their tier; only tweak the tie-break within a tier.

| Rank | Tier | Examples | Notes |
|------|------|----------|-------|
| 10 | 主标识 (fixed left, stacked) | 客户名+单号, 供应商名+单号, 物料名+编码/规格 | `UniTableStackedPrimaryCell` + `UNI_TABLE_STACKED_PRIMARY_COLUMN_DEFAULTS`; secondary field its own `dataIndex` with `hideInTable: true` |
| 20 | 单据类型/分类 | contract_type, order_type | `uniTableKeepWidth` |
| 30 | 责任人 | salesman_name, buyer_name, owner | |
| 40 | 关键日期 | order_date → delivery_date → valid_to | 单据主日期先，履约/失效日期后 |
| 60 | 数量/金额 | total_quantity, total_amount, released_amount | `align: 'right'`, `uniTableKeepWidth` |
| 63-64 | 进度条 | work_order_push_progress, delivery_progress | `DocumentPushProgressBar`; typically 1 per page, max 2 |
| 80-89 | 审核阶段 | audit_phase, phase | |
| 90-91 | 生命周期 / 状态 (fixed right) | lifecycle_stage, status | `ListUniLifecycleCell`; `valueType: 'select'` |
| 92-95 | 系统字段 (near right, stacked) | 创建人+创建时间, 更新人+更新时间 | `uniformText` stacked; `uniTableKeepWidth`; may `hideInTable` on dense pages |
| — | 操作 (fixed right) | actions | `valueType: 'option'` |

## Detail page order (Descriptions)

详情抽屉基本信息字段序：业务单据 → [detail-drawer](../detail-drawer/SKILL.md)（`GLOBAL_DOC_DETAIL_BASIC_FIELD_RANK`）；基础资料 → [master-data-detail-drawer](../master-data-detail-drawer/SKILL.md)（`MASTER_DATA_DETAIL_BASIC_FIELD_RANK`，须显式传入）。本 Skill 不再另起详情排序。

## Stacked cells (reduce horizontal scroll)

Prefer stacking two related fields into one column over adding a column:

| Column | Primary (上行) | Secondary (下行) | Component |
|--------|----------------|------------------|-----------|
| 主标识 | 客户/供应商/物料名 | 单号 / 编码 规格 | `UniTableStackedPrimaryCell` / `MaterialStackedCell` |
| 创建 | 创建人 (created_by_name) | 创建时间 (created_at) | `UniTableStackedPrimaryCell` `uniformText` |
| 更新 | 更新人 (updated_by_name) | 更新时间 (updated_at) | `UniTableStackedPrimaryCell` `uniformText` |

Rule: the stacked column carries `uniTablePrimaryFlex`/`uniformText`; each stacked field still keeps its own `dataIndex` column with `hideInTable: true` so search, sort, and export keep working.

## Common (audit) field completion — full stack

Base model (`riveredge-backend/src/infra/models/base.py`) only provides `uuid / tenant_id / created_at / updated_at`. Every 单据 model MUST additionally declare and populate:

| 字段 | 代码 | 类型 | 说明 |
|------|------|------|------|
| 创建时间 | created_at | 时间 | 基类提供（入库时间） |
| 创建人 | created_by | int (关联用户) | 服务层写入 |
| 创建人姓名 | created_by_name | str | 反范式，列表直接展示，免 join |
| 更新时间 | updated_at | 时间 | 基类提供（最后修改时间） |
| 更新人 | updated_by | int | 服务层写入 |
| 更新人姓名 | updated_by_name | str | 反范式 |
| 删除时间 | deleted_at | 时间 | 软删除（进回收站时间） |
| 删除人 | deleted_by | int | 软删除操作人 |
| 删除人姓名 | deleted_by_name | str | 反范式 |

Rules:
- Populate `*_by` + `*_by_name` in service `create` / `update` / soft-`delete`. Reference pattern: `riveredge-backend/src/apps/kuaizhizao/services/customer_material_registration_service.py` (create ~L79-82, soft delete ~L723-735).
- Soft delete sets `deleted_at` + `deleted_by(+name)`. Exclude `deleted_*` from normal responses via `PydanticMeta.exclude`; expose only in recycle-bin / audit views.
- Response schema exposes `created_by_name` / `updated_by_name` so the frontend stacked cell shows a name, not an ID/GUID.

## Additional resources

- Full rank tables, backend field template snippet, service populate + soft-delete pattern, and a per-document compliance checklist: see [reference.md](reference.md).
