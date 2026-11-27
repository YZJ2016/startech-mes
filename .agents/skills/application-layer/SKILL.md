---
name: application-layer
description: >-
  RiverEdge 应用四层契约与注册清单：应用中心顺序为 基础 → 专业 → 行业 → 定制。
  基础/专业为官方通用 APP（免费 vs License）；行业为按行业特性启用的小场景插件；
  定制为按客户需求组织菜单/插件/完全自定义页面。Use when registering a new app,
  writing manifest.json, choosing market_category / is_pro / is_dedicated,
  industry_extensions, app code prefix (kuai* vs ind-*), or placing apps in
  application center tabs.
disable-model-invocation: false
---

# 应用四层契约（注册与分类）

**新建或改动任何应用 manifest、应用中心分类、行业目录、定制绑定前，先读本 Skill。**

长文细则：`kuaigeyun-mes/docs/core/application-layer-contract.md`
应用中心 UI 顺序真源：`kuaigeyun-mes/riveredge-frontend/src/pages/system/applications/list/index.tsx`（`ThemedSegmented` options）

---

## 应用中心展示顺序（固定）

| 顺序 | Tab | 含义 |
|------|-----|------|
| 1 | **基础** | 官方通用 APP，主仓免费发布 |
| 2 | **专业** | 官方通用 APP，与基础同定位，仅 **License 收费** 门控 |
| 3 | **行业** | **按行业特性** 启用的小场景插件 |
| 4 | **定制** | **按客户需求** 组织菜单 / 插件 / 完全自定义页面 |

**禁止**把 Tab 顺序改成「基础 → 行业 → 专业 → 定制」。基础与专业必须相邻，表示同一类官方通用能力。

---

## 四层定位（一句话）

| 层 | 是什么 | 不是什么 |
|----|--------|----------|
| **基础** | 多数制造业都需要的单据、主数据、引擎 | 行业名、客户名、某一厂专属流程 |
| **专业** | 与基础相同的通用高级能力，仅许可不同 | 行业场景、客户整厂 OA |
| **行业** | 换行业后该场景本身无意义的小插件 | 第二套审批/消息/打印引擎；整厂定制 |
| **定制** | 租户绑定的整合层：拉依赖 + 聚合菜单 + 客户页 | 写回基础/行业默认；全站 compose 所有定制仓 |

---

## 判定三问（只进一层）

1. 多数制造业都需要？→ **基础**（能力因 License 仅高级版开放 → **专业**）。
2. 换行业后该场景无意义？→ **行业**。
3. 只有这家客户的组织、表单、清单、会签？→ **定制**。

禁止第四条路：把 2+3 揉进行业包，或在基础菜单/宿主页写死行业名。

**同一单据内的「流程通用、版式客户化」**：API/表/权限留宿主（如 `kuaiplm:project-proposal`），客户 PDF 表单 UI 复制到定制应用页；动手前必读 **`.agents/skills/dedicated-page-split/SKILL.md`**。

---

## 注册清单（新应用必做）

### 1. 基础应用

| 项 | 真源 |
|----|------|
| 仓库 | 主仓 `riveredge` |
| 编码 | `kuai*` 或中性名（如 `master-data`）；**禁止** `ind-*` |
| manifest | `is_pro: false`；不设 `is_dedicated`；不设 `market_category: industry/dedicated` |
| 菜单/字段 | 中性文案；无 ESD/PCB/SMT 等行业词 |
| 扩展 | 宿主留扩展点；**禁止** compile-time `import` 行业/定制包 |
| 分类 | 写入 `BASIC_APP_CODES` 或主仓默认可安装集 |

### 2. 专业应用

| 项 | 真源 |
|----|------|
| 仓库 | 本私有 Fork 单仓聚合在 `kuaigeyun-mes/`（4 个 PRO：`kuaiai` / `kuaireport` / `kuaiiot` / `kuaivision`，不拆独立 `kuaigeyun-pro` 仓） |
| 编码 | `kuai*`（与基础同族） |
| manifest | `is_pro: true` |
| 清单 | `proAppCatalog.ts` + `core/config/pro_app_catalog.py` |
| 启用 | License Key；应用中心「专业」Tab |
| 纪律 | 与基础相同产品边界；不得承载行业/客户流程 |

### 3. 行业插件

| 项 | 真源 |
|----|------|
| 仓库 | 本仓 `kuaigeyun-mes/`（本地口径：行业包保持免费，含 `spoke-wheel` 与 `ind-*`） |
| 编码 | 免费：**`ind-*`**（如 `ind-electronics`、`ind-mold`，及既有 `spoke-wheel`）；**禁止** `kuai*` |
| manifest | `market_category: "industry"`；`industry_extensions` 声明扩展 |
| 清单 | `industryAppCatalog.ts` + `industry_app_catalog.py` |
| 菜单 | 短：独立场景入口 + document 替代；挂侧栏 **行业包** 壳（`industry-pack`） |
| 扩展 kind | `replace`（profile/document）或 `standalone`；由 `IndustryExtensionRuntimeService` 启停 |
| 启用 | 免费行业：直接启用 |

### 4. 定制应用

| 项 | 真源 |
|----|------|
| 仓库 | 客户专属应用（如 `haoligo`、`haolisales`、`funide_oa`）不入主仓主线，在 `.gitignore` 排除 |
| 编码 | 客户专用 code（如 `funide-oa`）；**不得**进通用产品默认树 |
| manifest | `is_dedicated: true` 或 `market_category: "dedicated"` |
| 菜单 | 自有 `menu_config`，**path 须在 `/apps/{dedicated}/...`**（页在定制包、API 仍宿主）；`requires_apps` 后台拉起依赖；`hide_required_app_menus: true` 时抑制宿主侧栏（系统应用除外），禁用时恢复 |
| 可见性 | 未绑定租户：注册时跳过；绑定后仅绑定租户可见 |
| 扩展 | 可声明 `industry_extensions`；客户 profile 放定制包，不写回 `ind-*` 默认 |

---

## 编码前缀纪律

| 前缀 | 用途 |
|------|------|
| `kuai*` | **官方通用**（基础 + 专业） |
| `ind-*` | **行业免费**小场景插件 |
| 中性名 | 基础应用例外（`master-data`、`spoke-wheel` 等历史/社区包） |
| 定制 code | 定制仓独立命名；禁止回流主仓默认 manifest |

Python 包名：`code` 中 `-` → `_`（如 `ind-electronics` → `apps.ind_electronics`）。

---

## 扩展点（行业 + 定制共用）

| kind | strategy | 行为 |
|------|----------|------|
| `replace` | `profile` | 租户 `industry.ext.{profile_key}`；宿主菜单 path 不变 |
| `replace` | `document` | 宿主 path 不变；前端 document 替代到扩展页 |
| `standalone` | — | 模块内种子（模板、看板、清单） |

**禁止**基础应用 `import` 行业/定制模块；用 `host-capabilities` API 与扩展摘要。

---

## 仓库与部署（本私有 Fork 单仓布局）

| 层 | 仓库 | 说明 |
|----|------|------|
| 基础 + 行业免费 + 4 PRO | 主仓 `kuaigeyun-mes/` | 单仓聚合维护（4 PRO：`kuaiai`/`kuaireport`/`kuaiiot`/`kuaivision`） |
| 客户定制域 | 不入主仓主线 | 客户专属应用由 `.gitignore` 排除，不混入通用主线 |

租户侧可见性仍由 `core_application_dedicated_bindings` 另行控制。

---

## 改编码（禁止双份应用）

manifest `code` 变更时**不是**新装一个应用：

1. 在 `core/config/app_code_renames.py` 登记 `old_code → new_code`
2. 新增迁移：UPDATE 旧行或合并新旧双行（保留 `is_installed` / `is_active`）
3. `scan_and_register_plugins` 会自动调用 `_reconcile_renamed_application_codes`

禁止只改 manifest 让「扫描应用」插入新 code 而不合并旧行。

## 自检（提交前）

- [ ] 应用中心 Tab 归类与 manifest 一致（`resolveAppEdition` 逻辑）
- [ ] 改编码已登记 `app_code_renames.py` + 迁移，应用中心无同 manifest 双 code
- [ ] 行业免费 code 已进 `FREE_INDUSTRY_APP_CODES`；专业已进 `PRO_APP_CODES`
- [ ] 定制已配置 dedicated binding；未绑定时不向全员展示
- [ ] 权限码 `{code}:{module}:{action}` 与 manifest `permissions` 一致并已同步
- [ ] 平台更新日志（用户可见时）+ `zh-CN` 文案
- [ ] 未在基础/专业代码中硬编码行业名或客户名

---

## 相关文件

| 用途 | 路径 |
|------|------|
| 应用中心列表 + Tab 顺序 | `riveredge-frontend/src/pages/system/applications/list/index.tsx` |
| 专业清单 | `proAppCatalog.ts` / `pro_app_catalog.py` |
| 行业清单 | `industryAppCatalog.ts` / `industry_app_catalog.py` |
| 扩展运行时 | `IndustryExtensionRuntimeService` |
| 依赖菜单隐藏 | `hide_required_app_menus` + `MenuTakeoverService.apply_dedicated_shell_hide` |
| 契约长文 | `docs/core/application-layer-contract.md` |
| 定制页 vs 通用页分流 | `.agents/skills/dedicated-page-split/SKILL.md` |
