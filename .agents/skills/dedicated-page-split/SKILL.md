---
name: dedicated-page-split
description: >-
  定制页 vs 通用页分流：定制应用与通用应用绝对隔离，从通用复制进定制仓，禁止复用/import 通用前端。
  Use when creating or editing funide-oa / haoligo / other is_dedicated pages.
disable-model-invocation: false
---

# 定制页分流（通用原版 vs 定制副本）

**在 `funide-oa` / `haoligo` 或其它 `is_dedicated` 应用写页面前，必须先读本 Skill。**  
配套：`.agents/skills/application-layer/SKILL.md`、`.cursor/memory/features/haoligo-hr-menu-isolation.md`。

---

## 用户硬规矩（高于下文一切旧表述）

用户已多次明确（≥5 次，自 2026-10-11 起）：

> **定制应用与通用应用绝对隔离 / 绝对独立。从通用应用复制到定制应用，而不是复用。**

| 必须 | 禁止 |
|------|------|
| 页面、utils、services client **复制**进 `{dedicated}/` | 定制页 `import` 通用 app（`kuaioa` / `kuaiplm` / `kuaizhizao`…）前端模块 |
| 菜单只挂 `/apps/{dedicated}/...` | 侧栏/路由深链 `/apps/kuai*`；`export { default } from` 宿主页 |
| 改定制只动 custom 仓副本 | 用「复用宿主 service」「API 仍挂通用前端」顶用户要求 |
| 通用修复需要时：**再复制/对齐**进定制，或抽**平台级**共享（非通用业务 app） | 记忆库/Skill 写「复用 kuaioa」冒充隔离已完成 |

**助手不得**用本仓库旧笔记、旧 Skill、「省事」或「权限还是 kuaioa 码」否定上述规矩。用户话优先。

---

## 一句话

| 层 | 页面 / 前端模块 | 说明 |
|----|----------------|------|
| **通用** | `kuai*` 宿主页与其 services/utils | 只服务通用租户 |
| **定制** | `{dedicated}/pages/...` **整页副本** + 自有 `utils/` / `services/` 副本 | **禁止** import 通用 app 前端；菜单仅定制 path |

平台级能力（`components/`、`hooks/`、`utils/referenceDisplay`、`apiRequest` 等）可引用；**通用业务 app 目录不可引用**。

---

## 动手前三问

1. **多数制造业都需要？** → 改通用宿主页（中性、无客户模板）。
2. **只是字典/标签/预置差异？** → 通用 + 行业包/配置预置；不整页复制。
3. **该客户要独立页面或与通用文件隔离？** → **整页复制进定制仓** + 菜单定制 URL；**前端模块一并复制**，禁止再 import 通用 app。

**禁止**：在通用 app 硬套客户 PDF；定制页编译期绑通用业务模块。

---

## 决策表（快速）

| 信号 | 结论 |
|------|------|
| 客户 PDF/专属表单/会签 | 定制页（复制 + 自有 client） |
| 通用中性列表即可 | 通用页 |
| 好力 GO 人事/薪酬等 | custom `haoligo` 副本；**禁止** `import .../kuaioa/...` |
| 行业特性（ESD 等） | `ind-*`，不是定制整页 |

---

## 定制副本标准做法

### 前端（绝对隔离）

| 项 | 通用 | 定制 |
|----|------|------|
| 页面 | `kuai*/pages/...` | `{dedicated}/pages/...` 物理副本 |
| services / utils | 通用 app 内 | **复制**到 `{dedicated}/services/`、`{dedicated}/utils/`（或域子目录如 `hr/`） |
| 菜单 path | `/apps/kuai*/...` | **仅** `/apps/{dedicated}/...` |
| i18n | `app.kuai*.` 中性 | 可用 `app.{dedicated}.*`；勿在通用包写客户名 |

### 后端

- 能落在定制 app 自己的 API/表则落定制仓；**不得**以「仍 import 通用前端 service」偷懒。
- 若暂时仍调用已有 REST，client 也须是**定制仓内副本文件**，禁止从 `kuaioa/services` 直接 import。
- 权限码迁移到定制资源是后续债；**不能**用权限未迁完当借口继续 import 通用前端。

### 禁止

- 定制页 `import` 通用 app 的 pages / services / utils
- `export { default } from` 宿主页
- 把客户组件写进通用 app
- 平台更新日志写客户公司名

---

## 实施 checklist

- [ ] 页面在 `{dedicated}/pages/...`，无 `from '.../kuaioa|kuaiplm|kuaizhizao/...'`
- [ ] 所需 client/utils 已复制进定制仓
- [ ] 菜单 path 仅为 `/apps/{dedicated}/...`
- [ ] 路由在 `{dedicated}/index.tsx` 注册
- [ ] 未把「复用宿主」写回记忆库

```bash
# 定制菜单/路由不挂宿主页
cd riveredge-frontend && python scripts/scan_dedicated_page_split.py --fail-on high
# 人事等：再手工 rg "from .*/kuaioa/" apps/haoligo
```

| 级别 | 拦截 |
|------|------|
| **high** | 定制菜单深链 `/apps/kuai*`；lazy 宿主 pages；`export { default } from` 宿主 |
| **high（用户规矩）** | 新增/改动的定制页 `import` 通用业务 app 前端 |

---

## 相关

| 用途 | 路径 |
|------|------|
| 好力 GO 人事隔离 | `.cursor/memory/features/haoligo-hr-menu-isolation.md` |
| 应用四层 | `.agents/skills/application-layer/SKILL.md` |
| 分流门禁 | `riveredge-frontend/scripts/scan_dedicated_page_split.py` |
