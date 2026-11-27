---
name: module-center
description: >-
  RiverEdge PC 模块中心 / 工作台布局契约：指标卡 + 快捷入口 + 常用事项瀑布流卡片。
  Use when creating or editing 销售/采购/制造/仓储/设备/质检/财务/PLM/办公中心、
  ModuleCenterLayout / ModuleActionMasonry / ModuleActionPanel / ModuleChartPanel /
  ModuleFeedList / 瀑布流卡片 / 空数据 Empty / 图表卡 / 两列平衡 / 模块工作台,
  or fixing 事项区留白 / column-count 振荡.
disable-model-invocation: false
---

# 模块中心布局契约

改 **模块中心 / 工作台** 时先读本 Skill。瀑布流卡片细则见 [cards.md](cards.md)。试点是销售中心。

**试点（唯一对照实现）**：销售中心。

| 层 | 文件 |
|----|------|
| 页 | `apps/kuaizhizao/pages/sales-management/dashboard/index.tsx` |
| 壳 | `apps/kuaizhizao/components/module-center/ModuleCenterLayout.tsx` |
| 瀑布流 | 同目录 `ModuleActionMasonry.tsx` |
| 事项块 | `ModuleActionPanel` / `ModuleChartPanel` / `ModuleFeedList`（`layout="masonry"`） |

计划中心第三段用跟踪面板，不套瀑布流（`fullWidthRow` = `CoordinationPipelinePanel`）。

## 唯一真源（禁止第二路径）

| 关注点 | 真源 | 禁止 |
|--------|------|------|
| 壳 | 单一 `ModuleCenterLayout` | 页面自拼 `UniDashboard` + `Row` |
| 指标 | `ModuleKpiRow`（白底卡 + 语义色数字/图标浅底） | 手写 `Statistic`；整卡浓色/四色铺底 |
| 快捷 | `ModuleShortcutGrid`（主题色单色图标 + 浅底） | 手写宫格；复用 QuickEntry 多色芯片 |
| 常用事项 | `ModuleActionMasonry` + `layout="masonry"` | CSS grid 同行拉齐；`column-count` |
| 生产播报 | `ModuleBroadcastList` | `Timeline` 长句；Badge 圆点冒充状态 |
| 跟进/异常/公告 | `ModuleFeedList` | 各页手写边框 div 第三套行 UI |
| 事项标题装饰 | `detail-drawer-section-title-accent` | 标题前宫格 / 图表 ICON |
| 空数据卡 | **一律挂载**；卡内 `Empty` / 空表 / 空图 | 按有无数据卸卡；`hasData && <Panel>` 再造第二套可见性 |
| 计划中心例外 | KPI + 快捷 + `fullWidthRow` 跟踪面板 | 硬套瀑布流 |
| 角色首页 | 管理员在角色权限设 `home_path` | 代码/预设 seed 角色 → 中心 |

## 使用者原则（瀑布流卡片）

- 站在该模块**每天开门要处理的人**，不是管理员看热闹
- 信息：主标识 + 一个紧急信号 + 一个动作；禁止长说明、禁止间隔号「·」
- 功能：实用、高频、能点进去办完；`extra` 只「查看全部」
- **事项卡一律挂载**（含 0 条 / 无有效序列）；空态用 `Empty`、表 `locale.emptyText` 或空图，**禁止**因无数据不渲染整卡
- 可见性真源：`showMasonryCard`（恒为 `true`；保留旧参数签名兼容）
- 加载中：卡可挂载，`loading` 转圈
- 取数失败：`Result` + 重试留在壳内，不卸卡伪装「没这事」

## 卡片类型（统一）

| 类型 | 真源 | 用途 |
|------|------|------|
| 待办 | `ModuleTodoList` | 系统待办 |
| 紧凑表 | `Table size="small" tableLayout="fixed"` | 单据队列 |
| 动态行 | `ModuleBroadcastList` / `ModuleFeedList` | 播报 / 跟进 / 异常 / 公告 |
| 图表 | `ModuleChartPanel` + `ModuleTrendLine` / `ModuleChartMount` | 趋势、分布、账龄 |
| 排行 | `ModuleChartPanel` + Progress 条 | Top N |

徽章：非流程状态一律 `MarkerTag`（filled）。流程状态才 `StatusTag`（solid）。

## 瀑布流（必做）

事项区是**固定列宽的两条独立纵列**（小屏一列）。**没有 CSS 原生平铺**；禁止 grid 同行拉齐、`column-count`、量 DOM、`setTimeout` 重排。

```
- [ ] 1. actionRow 只包一层 ModuleActionMasonry（声明序左右轮流入列）
- [ ] 2. 子块一律 layout="masonry"；目录内事项卡一律挂载（空态 Empty/空表）
- [ ] 3. 挂载写法：直接渲染 Panel，或 `{showMasonryCard(...) && <Panel …>}`（助手恒 true）
- [ ] 4. 表格 tableLayout="fixed"；列宽稳定
- [ ] 5. 卡片序：五段（Todos → Urgent → Primary 成对 → Secondary → Analytics）；见下节与 cards.md
- [ ] 6. 1 张 → Masonry 自动单列通栏
```

### 五段卡序（全局真源）

声明序 = 视觉优先级（左列 1/3/5…，右列 2/4/6…；成对卡须相邻声明）。

| 段 | 代号 | 内容 |
|----|------|------|
| 1 | Todos | 系统待办（`MODULE_TODO_ID_PREFIXES` 有前缀才挂） |
| 2 | Urgent | 逾期 / 预警 / 滚动异常 |
| 3 | Primary | 主作业队列，**成对相邻**（入出、发收、待排在制…） |
| 4 | Secondary | 草稿、播报、动态、公告、近期流水 |
| 5 | Analytics | 趋势、分布、排行、账龄、状态结构 |

- 无 todos 前缀（委外、交机）：从 Urgent 起，禁止 `getTodosByModule('outsource'|'delivery')`。
- fullWidth 甘特（PLM/交机）在事项区之上，不算瀑布流段。
- 目标厚度：业务中心 6–9 卡；项目类 5–7 + 甘特；OA 5；专科（ESD）2–3。

各模块目录见 [cards.md](cards.md)。

### 两列瀑布流（声明序轮流）

`ModuleActionMasonry` 按 JSX **声明序**左右轮流入列（1→左、2→右、3→左…）。不量高度、不按权重重排。五段卡序靠页面声明顺序保证（待办在前、图表在后）。

禁止：

- CSS `grid` 两列同行拉齐
- CSS `column-count`
- 因无数据不挂事项卡（旧「有数据才挂」已弃用）

## 改中心页工作流

```
- [ ] 1. 壳：ModuleCenterLayout（kpiRow + shortcutRow + actionRow）
- [ ] 2. 指标：ModuleKpiRow；快捷：ModuleShortcutGrid（权限能进的入口）
- [ ] 3. 事项：按 cards.md 目录选卡并一律挂载；ModuleActionMasonry 声明序
- [ ] 4. i18n 默认只补 `zh-CN`（见 `.cursor/rules/i18n-zh-cn-only.mdc`）；禁止间隔号；菜单称「中心」不称「看板」
- [ ] 5. 不写角色 home_path
- [ ] 6. 新卡只吃页面已有数据或现有列表 API；无接口只写 cards.md 不写假卡
```

## 自检

- 大屏两列按声明序轮流、无同行 grid 留白；空数据仍见卡壳 + Empty
- 小屏收成一列
- 失败态留在壳内，不换第二棵树
- 各模块卡片类型与徽章统一
