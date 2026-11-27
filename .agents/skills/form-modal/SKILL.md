---
name: form-modal
description: >-
  RiverEdge PC FormModalTemplate layout contract: whole-form vertical order
  (header → detail → remarks → enable), ProForm grid children must be Col
  (Alert/hint via FormModalGridBlock), detail Table must not sit in grid.
  Use when creating or editing FormModalTemplate / 新建编辑弹窗 / 连接器配置表单,
  or fixing 提示框出格 / Alert 不在栅格 / 明细表裁切 / 表头表体错位 /
  备注启用位置 / 排位行字段序.
disable-model-invocation: false
---

# FormModal 栅格与明细表契约

改 **FormModalTemplate / 新建编辑弹窗** 时先读本 Skill。细则与零容忍条目同步于 `.cursor/rules/form-modal-detail-table-contract.mdc`。

**试点**

| 场景 | 文件 |
|------|------|
| 仅表头 + 提示框（grid 开） | `pages/system/application-connections/list/index.tsx`（高德连接器 `FormModalGridBlock` + `Alert`） |
| 表头 + 明细表（grid 关） | `plan-management/demand-management` 新建计划（`grid={false}` + 手写 `Row`/`Col` + `UniTableDetail`；备注在明细后） |

## 整单字段竖序（全站唯一，先于栅格细则）

**明细表算整单字段的一块**（排位行 / 行项目 / 物料明细等），不是装饰区。

有表头 + 明细时：

```
业务表头（两列）
  → 明细表（UniTableDetail）
  → 备注（倒数第二，通栏 span={24}）
  → 启用/开关（倒数第一）
```

| 对 | 错 |
|----|----|
| 编码 → 名称 → 产品线 → **排位行** → **备注通栏** → **启用** | 备注/启用塞在表头，明细在下面；备注半宽并排启用 |
| 「倒数第二/最后」相对**整张 Modal** | 只相对表头输入框，当明细「不算字段」 |

无明细：业务字段 → 备注（倒数第二）→ 启用（最后）。  
无启用：明细后仍是备注。

样板：`demand-management` 新建计划（`notes` 在 `UniTableDetail` **之后**）。

## 唯一真源（禁止第二路径）

| 关注点 | 真源 | 禁止 |
|--------|------|------|
| 整单竖序 | 表头业务 → 明细 → 备注 → 启用 | 备注/启用插明细前 |
| 提示 / Alert / 说明 / Divider | `FormModalGridBlock`（内部 `Col span={24}`） | 裸 `<Alert>` 当 ProForm children；负 margin / `overflow` 打洞对齐 |
| 有明细的 Modal | `grid={false}` | `grid` / `grid={true}` 再塞 Table |
| 表头多栏（有明细时） | 手写 `Row gutter={16}` + `Col span={8\|12\|24}` | 靠 ProForm `colProps` 当整页栅格，再塞 Table |
| 明细区 | Modal 内、**表头 Row 之外**的兄弟：`UniTableDetail` 或裸 `Table`；其后再跟备注/启用 | 明细塞进 `ProFormItem colProps` / grid 的 `Col` |
| 仅表头、无明细 | 可用 `grid` + 字段 `colProps` | 有明细后仍保留 `grid`；非字段节点不进 Col |
| 自定义控件（AutoComplete / 远程下拉等） | `ProFormField` + `colProps` + `renderFormItem` | 裸 `ProFormItem` 包控件（不进 Col，标签左裁切/出格） |

## 为什么裸 Alert 一定出格

`FormModalTemplate` 的 `grid` 会给 ProForm 包 `Row` + `gutter`（负边距）。  
`ProFormText` 等带 `colProps` 的字段会进 `Col`（有左右 padding），左右与输入框对齐。  
**裸 `Alert` / `Typography` / `Divider` 不是 Col**，会吃掉 Row 负边距，右侧比上下输入框更宽。

这是栅格机制问题，不是再调 `width` / `margin` 能修好的。

```tsx
// ✅
<FormModalGridBlock>
  <Alert title={hint} type="info" showIcon style={{ marginBottom: 16 }} />
</FormModalGridBlock>

// ❌ 连接器高德提示框出格
<Alert title={hint} type="info" showIcon style={{ marginBottom: 16 }} />
```

`FormModalGridBlock` 从 `components/layout-templates` 与 `FormModalTemplate` 一同导出。只用于 **grid 开启**（含模板在小屏强制 `grid`）的 children。

## 为什么明细表不能进 grid

同一套 Row gutter 负边距会把 Table 左右裁进 Modal `overflow`，或表头表体错位。有行项目/特性表时必须 `grid={false}`，表头手写 Row/Col，明细放在表头 Row **外面**。禁止用列宽、`overflow: visible` 掩盖。

## 改 FormModal 自检

```
- [ ] 1. 有明细 Table？→ grid={false}；表头手写 Row/Col；明细在表头 Row 外；备注/启用在明细之后
- [ ] 2. 整单竖序：业务表头 → 明细 → 备注 → 启用（明细算字段）
- [ ] 3. 无明细、grid 开？→ 每个非字段节点（Alert/说明/Divider）包 FormModalGridBlock
- [ ] 4. 禁止裸 Alert 当 ProForm / ProFormDependency 的直接 children
- [ ] 5. 自定义控件是否用 `ProFormField`（带 `colProps`），而非裸 `ProFormItem`
- [ ] 6. 禁止负 margin / overflow 打洞对齐提示框
```

改连接器/数据源配置表单时：搜索该页 `grid` 附近是否还有未包 `FormModalGridBlock` 的 `<Alert`。
