# 基础资料详情抽屉 — 路径与反例

## 路径速查

| 资产 | 路径 |
|------|------|
| 壳试点 | `riveredge-frontend/src/apps/kuaizhizao/pages/equipment-management/shared/equipmentMasterDataDetail.tsx` |
| 简单页试点 | `apps/master-data/pages/factory/plants/index.tsx` |
| 多板块切分 | `apps/master-data/components/CustomerDetailDrawer.tsx`（板块对；启用 Tag solid 为债） |
| 启用徽章 | `apps/master-data/utils/masterListPresentation.tsx` → `renderMasterActiveTag`；设备 `renderIsActiveTag` |
| 编辑 extra | `buildDetailDrawerEditExtra` |
| 详情 rank | `documentFieldAlignment.ts` → `MASTER_DATA_DETAIL_BASIC_FIELD_RANK`（`masterListCore` 再导出） |
| 模板 | `DetailDrawerTemplate`；`UniDetail` 仅为同文件别名 |
| 宽度 | `DRAWER_CONFIG.STANDARD_WIDTH` |

覆盖：`apps/master-data/pages/{factory,warehouse,materials,supply-chain,process}`。快制造**设备/模具/工装台账**已是独立详情页（`equipment/detail`、`molds/detail`、`tool-ledger/detail`），不再走本抽屉；维修/点检等业务单据走 [detail-drawer](../detail-drawer/SKILL.md)。

## 反例

| 现状 | 问题 | 修法 |
|------|------|------|
| 厂区 `column={1}` | 过窄，大量空白 | `column={2}` |
| 客户启用 `Tag variant="solid"` | 与列表 MarkerTag 分裂 | `renderMasterActiveTag` |
| 客户 `plainBody` + 请求代次清空 | 闪空；双路径 | 单一壳 loading 遮罩；同 uuid 刷新保留 |
| 把自定义字段塞进 `lines` 且标题像明细 | 与从表混淆 | 简单页可 `linesTitle=自定义字段`；多板块用独立 Section |
| 基础资料抄销售订单 HALF_WIDTH / 全链路 | 壳不对 | 本 skill |

业务单据 Linked 精简版、双树滑入 → 仍见 [detail-drawer/reference.md](../detail-drawer/reference.md)。
