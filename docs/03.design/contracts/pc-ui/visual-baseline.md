# 视觉基线

装饰色条和人名展示以本文为准。状态、类型等非指人字段仍按 UniTable 列表契约。

# 禁止左侧装饰色条（零容忍）

用户明确要求：**永久禁止**。典型 AI 生成样式，再出现不可接受。

适用范围：PC（`riveredge-frontend`）、工位端、移动端、弹窗、卡片、引用块、消息原文展示等一切 UI。

## 禁止

- `border-left: Npx solid <accent/primary>` 作装饰（含引用块、消息原文、提示条）
- `::before` / `::after` 画左侧竖条
- `box-shadow: inset Npx 0 0 <color>` 左边 inset 色条
- 卡片 / 列表选中项 / 面板标题旁的左侧 accent bar
- 类名或结构暗示「quote stripe」（如为好看再加回左色条）

## 应如何表达层次

用**四周均匀描边** + 浅底即可，例如：

```css
.panel {
  border: 1px solid rgba(0, 0, 0, 0.06);
  border-radius: 6px;
  background: #f7f8fa;
  padding: 10px 12px;
}
```

选中态同理：四周描边 + 背景提亮，禁止只加左边条。

## 允许（非装饰色条）

- 布局/输入框的 `border-left: none` 重置
- 中性分隔线（非品牌色竖条装饰）
- Ant Design 组件自带且无法关闭的边框（勿再包一层左色条）

## 自检

改 UI / CSS 前搜索：`border-left:`、`inset .* 0 0`、左侧 `::before` 色条。用户可见装饰不得出现。

# 人名不带框（零容忍）

用户明确要求：**给人名、发言人、对话人、操作人姓名等「指人」的展示加框（胶囊 Tag、描边 pill、圈住姓名的 Badge）不可接受**，视为不吉利；Agent 必须理解并永久遵守。

适用范围：PC、工位端、移动端、弹窗、列表、卡片、聊天气泡、消息时间线、审计「某某 于 某时」等一切**用户可见** UI。

## 禁止（指人字段）

- 用 `Tag` / `MarkerTag` / `StatusTag` / Ant Design `Badge` **包住整段人名**作装饰
- 给人名单独加 **border + 圆角 pill / 胶囊**（含 `ai-qa-history-card-tag--speaker` 一类）
- 用 **Avatar + 粗描边圈** 仅作装饰（功能头像除外）
- 列表/卡片里「发言人：张三」把 **张三** 放进带框 chip，而时间可以轻量装饰

## 允许

- **纯文字 + 可选小图标**（无 border、无背景块）：如 `UserOutlined` + 姓名
- **整卡片/整行** 的边框（框的是会话/单据，不是人名）
- **时间、状态、类型、编号** 等非「指人」字段仍可用 filled 徽章 / 轻量 capsule（与 `unitable-list` 契约一致）
- `@某人`、人员选择器 Select 的 **选项行**（控件本身，不是只读展示人名）

## 与其它规则

- 左侧色条：见上文「禁止左侧装饰色条」（仍禁止）
- 列表状态/类型：人名列走文字或 `UserAvatar`+姓名，勿为人名再套 Tag

## 自检

改 UI / 聊天气泡 / 历史侧栏 / 审计展示前：人名是否被 border/background pill 单独圈住？是则改为无框文字（图标可保留）。

参照实现：`riveredge-frontend/src/components/ai-assistant/index.less` 中 `.ai-qa-history-card-speaker`（无框） vs `.ai-qa-history-card-tag--time`（时间可带轻框）。
