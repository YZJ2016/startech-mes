---
name: permission-governance
description: >-
  RiverEdge 权限治理契约：改 RBAC / 复合页 / 跨模块次要读必读。Use when editing
  permissions / route_access / useResourcePermissions 门控 / affiliate_read_allowlist /
  reference display（read 或 display 回显）/ manifest 权限码同步, or deciding
  宿主页 vs 单模块页次要 list API 严格门控.
disable-model-invocation: false
---

# 权限治理（改 RBAC / 复合页必读）

真源：[`docs/core/permission-contract.md`](../../../docs/core/permission-contract.md)、[`permission-responsibility.md`](../../../docs/core/permission-responsibility.md)。

## 动手前

1. 这是宿主页还是单模块页？是否有 **次要** 跨模块 list API？
2. 次要读：默认 **严格** — `useResourcePermissions` + 无 `canRead` 不请求。
3. 次要读若需 OR：是否已在 [`affiliate_read_allowlist.py`](../../../riveredge-backend/src/core/config/affiliate_read_allowlist.py) 登记？禁止 route_access 内联 OR。
4. 后端 helper 的 module 参数是否为 **裸 module**（无 `app:` 前缀）？
5. 表单引用下拉：走 reference-display；放行靠目标 **`read` 或 `display`（矩阵「回显」）**。有无回显勾选只看 `reference_resources`；`module_references` / 宿主权限 / Provider 都不是授权真源。

## 复合页 checklist

- [ ] 每个 `XxxApi.list` 有关联 resource 的 `canRead` 门控
- [ ] 主资源失败才写 `*DetailError` / `setFormPageError`（物料 get）
- [ ] 次要失败：`console.error` 或空态，不用全局「权限不足」挡整页
- [ ] 写操作（设默认 BOM、批量改路线）用对应 `canUpdate` / `canCreate`
- [ ] manifest 改码 → 同步 → 后端依赖 → 前端同一 resource

## 提交前

```bash
cd riveredge-backend && python scripts/scan_permission_bypass.py --fail-on high
```
