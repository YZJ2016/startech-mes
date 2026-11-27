---
name: master-data-detail-drawer
description: >-
  RiverEdge PC master-data / 基础资料 detail drawer contract (customers, suppliers,
  materials, plants, warehouses, process catalogs).
  Pilot: EquipmentMasterDetailDrawer + plants page. STANDARD_WIDTH, 2-column
  Descriptions, MarkerTag 启用, edit extra, no lifecycle/full-chain/workflow.
  Use when creating or editing 基础资料详情抽屉, UniDetail, CustomerDetailDrawer,
  厂区/物料/客商/设备台账详情, or when a drawer is 编码+名称+启用 rather than 业务单据.
  Business documents (销售订单/工单/出入库) use detail-drawer skill instead.
disable-model-invocation: false
---

# 基础资料详情抽屉契约

适用：**主数据 / 基础资料 / 资产台账**（无单据生命周期、无下推、无全链路）。业务类单据（销售订单、工单、出入库、检验单等）走 [detail-drawer](../detail-drawer/SKILL.md)。

列表列宽/启用徽章 → [unitable-list](../unitable-list/SKILL.md)「主数据列表」。路径与反例 → [reference.md](reference.md)。

**试点**

| 层 | 文件 |
|----|------|
| 壳 | `apps/kuaizhizao/pages/equipment-management/shared/equipmentMasterDataDetail.tsx` → `EquipmentMasterDetailDrawer` |
| 简单资料页 | `apps/master-data/pages/factory/plants`（编码/名称/启用 + 自定义字段） |
| 多板块资料 | 客户基本/开票/扩展分组（`CustomerDetailDrawer` 板块切分；启用须 `MarkerTag`，勿抄裸 `Tag solid`） |

`UniDetail` = `DetailDrawerTemplate` 别名，只保留一个 import。

## 与业务单据的差别（不要混用）

| 关注点 | 基础资料 | 禁止（业务单据那套） |
|--------|----------|---------------------|
| 宽度 | `DRAWER_CONFIG.STANDARD_WIDTH` | `HALF_WIDTH` |
| Descriptions | `column={2}` `size="small"` | `column={3}`；厂区现状 `column={1}` |
| 正文 | `basic` + 可选 `lines`（子表/绑定）；多板块用多个 `DetailDrawerSection` | `collaboration` / `timeline` / `traceDocument` |
| 启用 | `MarkerTag` / `renderMasterActiveTag` / `renderIsActiveTag` | `StatusTag` solid；流程生命周期 |
| 字段序 | `MASTER_DATA_DETAIL_BASIC_FIELD_RANK` + `alignDescriptionColumns(cols, 该 map)` | 默认的 `GLOBAL_DOC_DETAIL_BASIC_FIELD_RANK` |
| 右上角 | 编辑（+ 领域辅助）；`buildDetailDrawerEditExtra` | 工作流 / 打印 / 下推 |
| 编辑 | 关抽屉或留壳 → **FormModal** | 独立单据编辑页 |
| 关联单据 | 一般无嵌套单据抽屉 | `openLinkedDocumentDetail` |

壳层仍遵守业务 skill 的**单一 Template + loading 遮罩 + 失败 Result**：禁止 loading/有数据双树；禁止失败 `onClose()`。

## 改抽屉工作流

```
- [ ] 1. 确认是基础资料（编码+名称+启用），不是业务单据
- [ ] 2. DetailDrawerTemplate（或 UniDetail）STANDARD_WIDTH；单一壳 + loading
- [ ] 3. basic：alignDescriptionColumns(cols, MASTER_DATA_DETAIL_BASIC_FIELD_RANK) → detailDrawerDescriptionItems；column={2}
- [ ] 4. 启用 MarkerTag；板块 titleAccent（默认开）
- [ ] 5. extra：编辑（canUpdate）；无审核工作流
- [ ] 6. 子表走 lines；自定义字段单独一节（不要占用 collaboration）
```

## 插槽

| 插槽 | 用途 |
|------|------|
| `title` | 资料名；有编码可次级色 + 复制 |
| `extra` | 编辑；客商可加「新建跟进」等辅助。无 `UniWorkflowActions` |
| `basic` | 编码/名称/类型/联系/启用 |
| `lines` | 子表（库位、方案绑定）或仅一张从表 |
| `plainBody` | **仅**客商等多板块：多个 `DetailDrawerSection`（基本/开票/扩展/自定义）。不要因此再加生命周期/全链路 |

简单资料（厂区/车间）不要 `plainBody` 砌卡片，走 `basic` + 有内容才设 `lines`。

## 基本信息字段排序

须 **显式** `alignDescriptionColumns(cols, MASTER_DATA_DETAIL_BASIC_FIELD_RANK)`（默认 map 是业务单据的，会排错）。

| Rank | 区块 | 键 |
|------|------|-----|
| 10–12 | 编码 → 名称 → 简称/规格 | `code` / `material_code`，`name`，`shortName` / `spec` |
| 20 | 类型/分类 | `category` / `type` / `warehouseType` |
| 30–33 | 联系 | `contactPerson`，`phone`，`email`，`salesmanName` |
| 40 | 启用 | `isActive` / `is_active` |
| 50–51 | 地址 / 说明 | `address`，`description` |
| — | 自定义字段 | `CustomFieldsDetailSection`（系统字段之前） |
| 92–93 | 系统 | `createdAt` / `updatedAt`（及 `*_by_name`） |

camelCase 与 snake_case 都已登记。新字段只加进该 map 同段位。

## 右上角操作

从左到右：领域辅助（跟进等）→ **编辑**（`canUpdate`，开 FormModal）→ 删除仅当该页详情确需（默认放列表行）。

容器：`DetailDrawerActions` / `buildDetailDrawerEditExtra`。默认 Button，不要 `type="link"`。无打印、无工作流，除非该资料真有打印权限（极少）。

## 完成前自检

- 宽度 720 档，不是 50%。
- 无全链路 Tab、无生命周期步进、无 `UniWorkflowActions`。
- 启用是 MarkerTag filled，不是流程 StatusTag。
- 字段序走 `MASTER_DATA_DETAIL_BASIC_FIELD_RANK`，不是销售订单 rank。
