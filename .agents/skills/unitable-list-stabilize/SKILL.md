---
name: unitable-list-stabilize
description: >-
  Page-by-page UniTable list stabilize/migrate workflow for RiverEdge PC.
  Manifest menu order, sparse unstack, single RemainderFlex, Marker vs Status,
  rowActionKind, persistence bump. When user says 不要做一个问一个 / 减少确认 /
  继续完善, work pages sequentially in one turn without asking between pages;
  never Task-sweep or parallel-edit. Use when continuing list layout fixes
  across a module (售后/绩效/物流/轻财务/主数据等), or preventing 猜菜单序/叠补丁.
disable-model-invocation: false
---

# UniTable 列表逐页稳定改造

布局与三桶规则见 [UniTable 列表契约](../../../docs/03.design/contracts/pc-ui/unitable-list.md)。逐页范围及验证记录写入对应 spec。

## 硬禁（零容忍）

| 禁 | 含义 |
|----|------|
| **严禁并行/子代理扫** | 禁止 Task/子代理扫模块、禁止同轮并行改多页；本人按 manifest **顺序逐页**改可以连续多页 |
| **严禁猜序** | 菜单「下一页」只认应用 `manifest.json` 的 navigation 顺序，**禁止**用 `zh-CN` key 序、文件系统序、对话记忆冒充 |
| **严禁叠补丁** | 不修桶根因（KeepWidth / RemainderFlex / SystemFixed）而抬 max、灌首列、页面再写操作列 width |
| **严禁每页追问** | 用户已说「不要做一个问一个」时，禁止「改完即停 + 点名再说」；非 UniTable 写原因后立刻做下一页 |

用户说「继续」= 按 manifest 从下一页起**连续逐页改**，不要每页停下来问「点名再说」。
用户说「减少确认 / 不要做一个问一个 / 逐页完善某某模块」= **同一轮内按菜单序连续改多页**（仍禁止 Task/子代理并行扫、禁止一次 diff 糊多页）；非 UniTable 写明原因后立刻做下一页需改的 UniTable。回合结束只汇报已改清单与当前停在哪，**禁止**「点名再说」。
仍禁止：并行改多页、子代理扫模块、为赶进度叠补丁。

## 开工前（本页唯一）

```
- [ ] 1. 用户点名了哪一页？未点名则只回「下一页是 X（manifest），点名再说」——除非用户刚说「继续」且上轮已写明下一页
- [ ] 2. 打开该 app 的 manifest.json，确认本页与「下一页」在 navigation 中的真实顺序
- [ ] 3. 判定是否 UniTable 列表：看板 / 周矩阵 / 设计器 / KuaizhizaoReport → 跳过并写明，再点名再下一页
- [ ] 4. 读本页 index（列定义 + FormModal 字段序 + persistence id）；对照同模块已改好样板（绩效：holidays / hourly-rates）
- [ ] 5. 只改本页 + 本页必需的 GLOBAL rank key（能页面专用 key 就不要挪全局共用段位）
```

## 本页改造清单（稀疏列表默认）

绩效/售后配置类、主数据多数页：**业务列不堆叠**；**审计叠列保留**（`buildDocumentAuditColumns`）。

**列稀疏 → 适当加宽（表头 + 表身）**：列少时不要套密集单据的窄 KeepWidth（如金额列 110）。KeepWidth 取 **max(表头全文含单位括号+排序钮, 表身典型内容)**，禁止只按单元格数字估宽导致表头裁切；余量仍只给至多一列 RemainderFlex，禁止靠灌首列/抬 max 装宽裕。

```
- [ ] 取消业务名码/伙伴叠列；按 FormModal 字段序分列
- [ ] 列序：alignProColumns + GLOBAL（或仓储 WAREHOUSE）；新 key 进同段；序跟表单，不跟旧数组书写
- [ ] 列宽：短码/数量/日期/徽章 → KeepWidth；长短不一文本 → 至多一列 RemainderFlex
- [ ] 稀疏页 KeepWidth：表头能完整显示 + 表身够用；长表头（带「元/时」等）优先加宽该列，勿裁切表头
- [ ] 禁止：短标签（仓库名、启用）挂 RemainderFlex；禁止同页两个 RemainderFlex
- [ ] 徽章：流程/生命周期 → StatusTag + key lifecycle + fixed right；启用/类型/是否 → MarkerTag + UNI_TABLE_MARKER_BADGE_COLUMN_DEFAULTS
- [ ] 行操作：rowActionKind；禁止 valueType:'option'、Space 包一层、页面传 icon/children 文案
- [ ] bump columnPersistenceId（改宽/改序/改叠都要 bump）
```

单据类叠列规则见 [UniTable 列表](../../../docs/03.design/contracts/pc-ui/unitable-list.md)。稀疏列表的原则适用于对应页面类型。

## Rank 改动纪律

- 优先：页面列 `key: 'domain_specific_*'` 再进 GLOBAL 新段位
- 改共用 `dataIndex`（如 `weight` / `calc_type`）前先 `rg` 谁在用；会伤其它页则拆专用 key，禁止为单页挪全局段位却不管撞击
- 改宽不改 key；改序只动 rank

## 收工协议

**默认（用户未说「不要问」）**：改完当前页停；回复点名下一页即可，勿追问确认。

**用户已说「不要做一个问一个 / 减少确认 / 继续完善某模块」**：同一轮按 manifest **连续改下去**；每页仍各自完整自检；回合末统一汇报。

```
本轮已改：
- **{页}** — {要点}；`{persistence}`
跳过：{名}（原因）
停在下一待改：**{名}**（`{path}`）
```

## 模块进度真源

| 域 | 列表根 | 序真源 | 跳过例 |
|----|--------|--------|--------|
| 绩效 | `pages/performance/` | kuaizhizao `manifest.json` 绩效段 | shift-rosters 周矩阵；工作台；报表 |
| 售后 | `pages/after-sales-service/` | 同上售后段 | 售后中心看板 |
| 物流 | `pages/logistics-management/` | 同上物流段 | 跟踪时间轴页 |
| 轻财务 | `apps/kuaicaiwu/pages/` | kuaicaiwu `manifest.json` 整棵 navigation | 财务中心看板；总账设置表单；期初录入表；账簿/结账/出纳非列表壳；三大报表 |


样板与字段细节见[列表参考](../../../docs/03.design/contracts/pc-ui/unitable-list-reference.md)。

## 与「继续」对话的配合

| 用户说 | 代理做 |
|--------|--------|
| 继续 / 继续完善 XXX | 从下一页起按菜单序连续改；禁止每页追问 |
| 不要做一个问一个 | 同上；禁止「改完即停 + 点名再说」话术 |
| 用子代理把模块都改了 | **拒绝**；本人按序逐页改 |
| 顺便把无关页也改了 | **拒绝跨菜单乱序**；只认 manifest 下一页 |
