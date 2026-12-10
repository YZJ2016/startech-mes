# PC 业务单据开工门禁

适用于新建或大幅补全业务单据、主数据和设置类列表。先读工作 spec 的范围与验收，再按规则路由选择列表、字段、弹窗、抽屉和权限契约。可用 AOCI 或代码图定位同类入口。业务单据优先对照报价单和销售合同，主数据及设置列表选同类型样板。

| 检查 | 交付要求 |
| --- | --- |
| 权限 | UniTable 的 `permissionResource` 与 manifest 模块一致，行操作和批量入口按对应 action 与业务状态门控。 |
| 新建 | 同时配置 `showCreateButton`、`createButtonText` 和 `onCreate`。标题用 zh-CN 的「新建XXX」。快捷键提示只包新建文案。 |
| 行缓存 | `onTableDataChange` 更新 ref，禁止在 `request` 内写行缓存。选中与打开详情是独立操作。 |
| 列与状态 | 按 rank 与 `alignProColumns` 对齐，生命周期列遵循右固定契约。涉及布局、排序或持久化含义时检查 `columnPersistenceId`。 |
| 字段与审计 | 备注用 `common.remark`。需要审计时核对后端写入和显示名，隐藏列 builder 必须得到所需的翻译函数。 |
| 开发完成 | 业务单据路线须覆盖新建、表单、详情、状态门控和必要的批量、打印、下推、导出。将适用项写进 spec 后执行。 |

执行步骤仍由外层 `.agents/skills/new-document-page/SKILL.md` 提供，正式规范按 [规则路由](../../../00.rules-index.md) 逐项读取。交付时核对 zh-CN、声明权限、用户可见更新日志和专项验证。审计、跨租户、表单交互及失败场景的实际结果写回 spec。
