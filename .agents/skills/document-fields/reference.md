# Reference: 单据字段补全与排序

Detailed tables and templates for the `document-fields` skill. Read this when you need the full rank map or the backend field/service templates.

## 1. Full list-page rank map

Model this after `SALES_DOC_LIST_FIELD_RANK` in `riveredge-frontend/src/apps/kuaizhizao/pages/sales-management/shared/documentFieldAlignment.ts`. Multiple `dataIndex` keys may share a rank (they resolve per document type). Unranked columns default to 10000 (rendered last, before fixed-right).

| Rank | Field keys (examples) | Tier |
|------|-----------------------|------|
| 10 | order_code, quotation_code, contract_code, forecast_code, supplier_code, material primary | 主标识 (fixed left, stacked) |
| 11 | forecast_name, version_no | 主标识副 |
| 20 | customer_name, supplier_name | 主体 |
| 30 | salesman_name, buyer_name | 责任人 |
| 31 | salesman_id | 责任人副 |
| 40 | order_date, quotation_date, contract_date | 单据主日期 |
| 41-44 | start_date, end_date, valid_to, delivery_date | 履约/失效日期 |
| 50-51 | forecast_period, forecast_type, contract_type | 业务分类 |
| 60-62 | total_quantity, total_amount, released_amount | 数量/金额 |
| 63-64 | work_order_push_progress, order_push_progress, downstream_push_progress, computation_push_progress, outbound_push_progress, delivery_progress | 进度条 |
| 89 | audit_phase, phase | 审核阶段 |
| 90 | lifecycle_stage | 生命周期 (fixed right) |
| 91 | status | 状态 |
| 92 | updated_at (or 更新堆叠列) | 系统字段 |
| 93 | created_at (or 创建堆叠列) | 系统字段 |

When adding a new document type, extend the rank map with that document's identifier/date/amount keys at the matching tier rather than introducing a new tier.

## 2. Full detail-page rank map

已迁至 [detail-drawer](../detail-drawer/SKILL.md) 与 [detail-drawer/reference.md](../detail-drawer/reference.md)。真源：`GLOBAL_DOC_DETAIL_BASIC_FIELD_RANK` + `alignDescriptionColumns`。

## 3. Frontend usage template

```tsx
import { alignProColumns } from '../shared/documentFieldAlignment'
import {
  UniTableStackedPrimaryCell,
  UNI_TABLE_STACKED_PRIMARY_COLUMN_DEFAULTS,
} from '../../../../../components/uni-table/stackedPrimaryColumn'

const columns: ProColumns<Doc>[] = [
  {
    title: `${t('...customer')} / ${t('...code')}`,
    dataIndex: 'order_code',
    ...UNI_TABLE_STACKED_PRIMARY_COLUMN_DEFAULTS,
    fixed: 'left',
    render: (_, r) => (
      <UniTableStackedPrimaryCell primary={r.customer_name} secondary={r.order_code} />
    ),
  },
  // 创建人/创建时间 stacked column (near right)
  {
    title: t('common.createdAt'),
    dataIndex: 'created_at',
    uniTableKeepWidth: true,
    hideInSearch: true,
    render: (_, r) => (
      <UniTableStackedPrimaryCell
        primary={r.created_by_name ?? '-'}
        secondary={r.created_at ? formatDateTime(r.created_at, 'YYYY-MM-DD HH:mm') : '-'}
        secondaryCopyable={false}
        uniformText
      />
    ),
  },
  // secondary-only fields kept for search/export but hidden in table:
  { title: t('...customerName'), dataIndex: 'customer_name', hideInTable: true },
]

// enforce order — do NOT columns.sort(...)
const alignedColumns = alignProColumns(columns, SALES_DOC_LIST_FIELD_RANK)
```

## 4. Backend model field template

Base (`core/models/base.py` → `infra/models/base.py`) already gives `uuid / tenant_id / created_at / updated_at`. Add the rest per document model:

```python
class SomeDocument(BaseModel):
    tenant_id = fields.IntField(description="租户ID")
    # ... domain fields ...

    created_by = fields.IntField(null=True, description="创建人ID")
    created_by_name = fields.CharField(max_length=100, null=True, description="创建人姓名")
    updated_by = fields.IntField(null=True, description="更新人ID")
    updated_by_name = fields.CharField(max_length=100, null=True, description="更新人姓名")
    deleted_at = fields.DatetimeField(null=True, description="删除时间（软删除，进回收站时间）")
    deleted_by = fields.IntField(null=True, description="删除人ID")
    deleted_by_name = fields.CharField(max_length=100, null=True, description="删除人姓名")

    class PydanticMeta:
        exclude = ["deleted_at", "deleted_by", "deleted_by_name"]  # only expose in recycle-bin views
```

`*_by_name` is denormalized so list pages show a name without joining the user table. Adding fields requires an Aerich migration.

## 5. Service populate + soft-delete pattern

Reference: `riveredge-backend/src/apps/kuaizhizao/services/customer_material_registration_service.py`.

On create/update, resolve the user name once and write both id and name:

```python
user_info = await self.get_user_name(created_by)  # or existing user lookup
obj = await SomeDocument.create(
    ...,
    created_by=created_by,
    created_by_name=user_name,
    updated_by=created_by,
    updated_by_name=user_name,
)
```

On soft delete, set `deleted_at` + `deleted_by(+name)` (the existing reference at ~L721-735 writes `updated_by`/`updated_by_name` on delete; the spec additionally sets explicit `deleted_by`/`deleted_by_name`):

```python
now = datetime.now()
user_name = await self.get_user_name(deleted_by)
obj.deleted_at = now
obj.deleted_by = deleted_by
obj.deleted_by_name = user_name
obj.updated_by = deleted_by
obj.updated_by_name = user_name
await obj.save()
# cascade the same to child item rows
```

## 6. Response schema display rule

Expose the denormalized names so the frontend stacked cell renders a name, not an ID:

```python
class SomeDocumentResponse(BaseSchema):
    created_at: datetime
    created_by_name: Optional[str] = None
    updated_at: datetime
    updated_by_name: Optional[str] = None
    # deleted_* only on recycle-bin / audit response schemas
```

## 7. Per-document compliance checklist

```
Backend
- [ ] Model declares created_by/created_by_name, updated_by/updated_by_name, deleted_at/deleted_by/deleted_by_name
- [ ] PydanticMeta.exclude hides deleted_* from normal responses
- [ ] Aerich migration added for new columns
- [ ] create/update writes *_by + *_by_name
- [ ] soft delete writes deleted_at + deleted_by(+name)
- [ ] Response schema exposes created_by_name / updated_by_name

Frontend
- [ ] Columns assigned to correct rank tiers
- [ ] alignProColumns(cols, RANK) wraps the array; no columns.sort(...)
- [ ] 主标识列 stacked + fixed left; 生命周期/状态 + 操作 fixed right
- [ ] 创建人/创建时间 and 更新人/更新时间 stacked (uniformText), near right
- [ ] Stacked secondary fields kept as hidden dataIndex columns for search/export
- [ ] Detail page uses alignDescriptionColumns with the detail rank map
```
