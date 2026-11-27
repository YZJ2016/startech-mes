---
name: no-fallback-patches
description: >-
  硬拦截五禁：补丁、兼容、映射、兜底、猜测。缺数据/旧格式/403/时区/权限须修真源或迁移，
  禁止读侧补全、alias、双路径、空 catch、未核实就试改。Use when tempted to add fallback,
  compatibility shim, alias map, enrich on read, default 未知/-, if old_fmt else new_fmt,
  or tweak CSS/API without verifying the real source and that the change applies.
disable-model-invocation: false
---

# 五禁：补丁 / 兼容 / 映射 / 兜底 / 猜测

与 `.cursor/rules/no-fallback-patches.mdc` 配套。**硬拦截**：发现下列模式即停，改真源或先查证据。

## 五禁速查

| 禁 | 一句话 | 看到就停 |
|----|--------|----------|
| 补丁 | 展示对了，真源仍坏 | `_enrich_`、读时 `JOIN` 补字段、前端绕 API |
| 兼容 | 新旧两套逻辑并存 | `if (legacy)`、`oldCodeMap`、保留坏默认 |
| 映射 | 错码/空值靠表翻译 | alias、旧码→新码、status 字符串对照 |
| 兜底 | 失败当成功 | `catch {}`、`?? '-'`、`|| '未知'`、A 失败试 B |
| 猜测 | 没核实就试 | 不读组件 props/API 就写样式；上一版无效仍同路径加大数值；gap+margin 叠两层 |

## 决策树（缺数据 / 不对 / 旧格式 / UI 不对）

```
数据不对或为空
├─ 写路径是否应写入但未写？ → 修写路径 + 必要时迁移回填历史
├─ 契约/API 是否不一致？ → 修契约一端为唯一真源
├─ 迁移是否未跑？ → 补迁移，禁止读侧补
└─ 禁止 → 报表/列表 read enrich、前端 default、映射表

UI/布局不对
├─ 库/组件是否提供 styles、role、token 真源？ → 优先走该 API，再必要时 Less
├─ 上一手改动是否已验证生效（DevTools/文档）？ → 未生效则换路径，禁止同路径盲加码
└─ 禁止 → 连调 px、叠 margin+gap、猜 class 名
```

## 允许 vs 禁止（易混）

| ✅ 允许 | ❌ 禁止 |
|---------|---------|
| 迁移 SQL/Python 回填历史行 | 读 API 时查 Material 补 name |
| 序列化层统一时区（契约规定处） | 业务代码再硬 `+8` |
| manifest 声明权限码 | `actionFallback` 猜 action |
| 明确 `throw` / 用户可见错误 | 空 catch 继续 |
| 单页修真源后全站同一契约 | 只改一页 report 让它不空 |
| 读源码/DOM 后一次 token 级调整 | 多轮「几乎没变 → 突然过大」的试数 |

## 代码气味（grep 自检）

动手前可搜（命中则解释为何不是五禁，否则删）：

- `enrich`、`fallback`、`legacy`、`compat`、`shim`、`alias`、`old_.*map`
- `?? '-'`、`|| '未知'`、`defaultValue.*未知`
- `catch\s*\(\)\s*\{\s*\}`、`catch.*\{\s*//`
- `if\s*\(.*old.*fmt|legacy.*\)`

## 与专项契约

| 领域 | Rule |
|------|------|
| 时区 | `timezone-contract.mdc` |
| 权限 | `permission-contract.mdc` |
| 批量改造 | `no-batch-codemod.mdc` |
| 投机写法 | `no-speculative-shortcuts.mdc` |

## 收工标准

- 真源表/写路径/契约已修
- 历史数据有迁移则已含回填
- 无新增读侧补全、映射表、双路径
- 失败路径可观测（非静默）
- UI/样式改动能说明「真源在哪、为何这次会生效」

## 禁止话术（对用户/对自己）

- ❌「先加个兜底让页面能看」
- ❌「旧数据兼容一下，新数据走新逻辑」
- ❌「读的时候 JOIN 一下就行」
- ❌「再调大一点 gap 试试」
- ✅「写路径缺字段，补迁移 + 修过账」
- ✅「间距走 Bubble role.styles.root + token，已对齐组件真源」
