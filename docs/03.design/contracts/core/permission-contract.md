# 系统权限契约（RBAC）

与后端 [permission_contract.py](../../../../kuaigeyun-mes/riveredge-backend/src/core/config/permission_contract.py)、前端 [permissionContract.ts](../../../../kuaigeyun-mes/riveredge-frontend/src/utils/permissionContract.ts) 对齐。

## 权限码

- 格式：`{app}:{module}:{action}`。
- `action` 仅来自 `STANDARD_ACTIONS`（[permission_action_spec.py](../../../../kuaigeyun-mes/riveredge-backend/src/core/config/permission_action_spec.py)）。
- **唯一声明**：应用 `manifest.json` 的 `permissions` + 核心注册表；改码后须权限同步。

## 基线权限

- 真源：`PermissionRegistryService.BASELINE_PERMISSION_CODES`（前端镜像 `BASELINE_PERMISSION_CODES`）。
- 当前：个人中心 8 码（`system:user-profile|preference|message|task` × `read|update`）。
- 新建角色 / 预设 / 矩阵保存 / 权限同步强制授予；矩阵不可取消。
- UserPermissionService 对有角色用户合并基线。禁用前端勾选不能替代服务端合并。

## 后端

| 场景 | 真源 | 禁止 |
|------|------|------|
| 新业务 / 非标准 REST | `require_permission_codes(...)` | 在 `access.py` 堆路径特例而不改 manifest |
| 应用标准 REST | `require_*_module_access("裸module")` 等契约 helper | 传入 `master-data:material` 等含 app 前缀的 module（双前缀） |
| 审核 | `review_permission_codes` / manifest `audit` | 用 `update` 代替审核 |
| 细粒度 RBAC | `require_permission_codes(..., check_abac=False)` 默认 | 用 ABAC 替代未授予的 RBAC |

`require_module_access(app, module)` 为遗留路径推断，新代码禁止用于 master-data / kuaizhizao / kuaicaiwu / haoligo 业务 API。

新业务采用显式权限码，或使用带 `route_permission_codes` 的明确依赖。禁止以 workspace 或非当前单据的资源冒充授权。应用断言须使用 manifest 一致的权限码，复用 `build_permission_code` 与 `review_permission_codes`。定制后端的 route access 不得回到通用路径推断。

### 应用 module 参数

`require_master_data_module_access("material")` 只收 **manifest 裸 module**（如 `material`、`process:route`），禁止 `master-data:material`。误传会导致 `master-data:master-data:material:read` 双前缀 403。

迁移期 `_normalize_module_code` 可剥前缀，但扫描器对双前缀调用 **fail-on high**；新代码不得依赖剥前缀。

## 前端

| 场景 | 真源 | 禁止 |
|------|------|------|
| 按钮 / 行操作 | `useResourcePermissions('app:module')` | HaoliGO 页直接 `hasPermission` |
| 审核 / 打印 | `hasReviewPermission` / `canPrint` | `hasPermission(..., 'update')` 门控审核 |
| 外协身份 | `role_type === 'external'` 且 `external_partner_type` 非空 | 角色名正则 / 权限推断厂内外 |

PC 与移动端按 `utils/externalPartner.ts` 的外协身份口径，与后端数据范围保持一致。外协身份用于展示和数据范围，不替代 RBAC。不从角色名称、缺失字段或异常推定厂内身份。

## 数据范围

RBAC 管「能否操作」；`DataScopeService` 管「能看哪些行」。不得用 ABAC 替代缺失的 RBAC 码。

## 宿主页跨模块读（复合页）

**默认严格分权**：宿主页（如物料）拉关联模块列表，须有该模块 `:read`；无权限则不请求，用宿主详情快照回显，区块隐藏或控件灰显。

**附属只读白名单**：仅 [affiliate_read_allowlist.py](../../../../kuaigeyun-mes/riveredge-backend/src/core/config/affiliate_read_allowlist.py) 登记的 GET 允许 `宿主:read OR 模块:read`。新增 OR 须先登记条目并 PR 审阅，禁止在 `*_route_access.py` 内联堆 OR。

**写操作**：改默认 BOM、设计器、批量改路线等仍须各模块对应 action（如 `engineering-bom:update`），白名单不覆盖写。

**错误面隔离**：仅 **主资源** API 失败可设置宿主 `*DetailError` / 整页 Result（如 `materialApi.get`）。关联图纸 / 路线 / 仓库 / 客户等 **次要** 请求失败：独立 try/catch，`console` 或空态，不得用 `getApiErrorMessage` 把次要 403 显示为「权限不足」阻塞宿主内容。

**表单引用**：采用 reference-display 与 `host_resource`。回显放行靠目标 `read` 或 `display`，矩阵回显勾选来自 `reference_resources`，`module_references`、宿主权限和 Provider 不授予回显权限。主数据试点仍沿用既有门控与快照。

## 展示与矩阵

- 矩阵勾选顺序：`manifest.json` → `permissions` 数组下标。
- 操作文案：`ACTION_DISPLAY_LABELS` → 同步 `core_permissions.name` → grant API `label`。页面不另排排序或回退显示。

## 自检

```bash
cd kuaigeyun-mes/riveredge-backend && python scripts/scan_permission_bypass.py --fail-on high
```

职责分工见 [`permission-responsibility.md`](./permission-responsibility.md)。
