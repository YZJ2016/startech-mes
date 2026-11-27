---
name: no-batch-codemod
description: >-
  硬拦截：禁止 python/shell codemod、Task 扫模块、批量 StrReplace 改多文件。
  Popconfirm/重构/补 import 必须逐页手工改并验证。Use when tempted to run
  convert_*.py, batch-fix imports, sweep a module with Task, or fix 80+ files
  with one script; or when user says 严禁批量 / 不要脚本.
disable-model-invocation: false
---

# 严禁脚本批量修改

与 `.cursor/rules/no-batch-codemod.mdc` 配套。用户说 **严禁批量** 时，本 Skill 优先级最高。

## 硬禁清单

1. **不得运行** `riveredge-frontend/scripts/convert_*.py` 及任何「遍历 src 写文件」脚本
2. **不得** 同一轮对多个文件应用相同 mechanical patch（含「批量补 import 一行」）
3. **不得** `Task`/`explore` 子代理并行编辑多页（只读探索除外，且子代理 **不得** 写代码）
4. **不得** 用 `git checkout HEAD -- 'glob'` 大面积回滚，除非用户 **明确** 指定范围与理由
5. **不得** 用批量脚本「修复」上一次批量改坏的后果

## 允许

- 单文件 `StrReplace` / 手工编辑
- 用户授权 **逐页** 时，连续多文件仍须 **逐文件** 手工 diff（见 [unitable-list-stabilize](../unitable-list-stabilize/SKILL.md) 流程锁，但 **不含** 脚本）
- 只读：`grep`、`rg`、`python scan_*.py`（无 `--fix`、无写盘）

## 单页改造流程（Popconfirm / 同类重构）

```
1. 读 git HEAD 该页 handler 完整逻辑
2. 只改当前文件：组件 + import + execute* + JSX
3. 本页 tsc / Vite 无语法错
4. 用户或自测：打开该页 + 点删除/撤回/下推
5. 下一页 —— 重复 1–4，禁止脚本
```

## 报错页处理

用户贴 **一个** 文件语法/`is not defined`：

- **只修该文件**（及该文件直接 import 的共享组件若确属根因）
- 修完汇报；**不** 提议「顺便脚本修其余 N 页」

## 已废弃脚本（勿运行）

| 脚本 | 后果 |
|------|------|
| `convert_confirm_to_popconfirm.py` | 87 页缺 import；函数体截断 |
| `convert_row_delete_confirm.py` | 同类风险 |
| `convert_inline_onclick_confirm.py` | 同类风险 |

需要全站同类改造：**逐页清单 + 手工改**，不用上述脚本。

## 与 unitable-list-stabilize 的关系

- **相同**：逐页、禁止 Task 扫模块改代码
- **本 Skill 更宽**：适用于 **任意** 前端批量改造（Popconfirm、import、rename），不限 UniTable

## 收工话术

- ✅「已修 X 页，请刷新验证；下一页是 Y，继续请说」
- ❌「已用脚本修 87 页 import」
- ❌「建议批量回滚 / 批量补全」
