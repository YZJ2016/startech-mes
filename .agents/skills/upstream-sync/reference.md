# upstream-sync 参考速查

判定口径与细则的唯一维护点是 [docs/06.upstream-sync/SOP.md](../../../docs/06.upstream-sync/SOP.md)；本文件只收录 SOP **没有**的执行速查与历史经验，不与 SOP 重复维护。

## 1. SOP 章节路由（细则一律回 SOP，不在此复制）

| 主题 | 真源 |
|------|------|
| 权威源、对照仓禁令、`kuaigeyun-aoci` 规则/Skill 吸收与 `--sync-rules-index` | SOP §1 |
| 三区分类处置（绿/黄/红）与多选项交用户 | SOP §2 |
| TSV 判定口径与 4 条防漏红线 | SOP §3 |
| 落地顺序、迁移号避让、只读预审并行、临时工作区、大规模冲突方法论（merge-file 陷阱/推送门禁） | SOP §4 |
| 9 PRO 应用 + 5 行业包映射表（本地定位与同步策略） | SOP §5 表格 |
| 六源逆向推理证据链（测试/迁移/AOCI/dist/文案/本地底座）与 dist 孤证禁令 | SOP §5.1 |
| L1/L2/L3 可复刻性分级与「先清单后动手」 | SOP §5.2 |
| 分层验证、台账瘦身归档、双仓提交原子顺序 | SOP §6 |

## 2. AUTO_DOMAIN_OUT 规则（真源=脚本，勿在此维护清单）

[scripts/sync_upstream_audit.py](../../../scripts/sync_upstream_audit.py) 的 `AUTO_DOMAIN_OUT_PREFIXES` / `AUTO_DOMAIN_OUT_EXACT` / `AUTO_DOMAIN_OUT_REGEXES` 是唯一清单；命中即 `SKIP[rule-out]` 无需入册（当前覆盖 `fast-deploy/`、`haoligo`、`haolisales`、`funide_oa`/`funide-oa`、`platformUpdateLogDedicated.ts`；其余客户域如 `chenao`/`lianzhi`/`haier_iot` 不在自动规则内，须人工标 `domain-out`）。

**注意聚类误划**（历史踩坑）：海尔域提交内 `core` 侧 NAS/超时中间件改动是**通用件**，别因同提交聚类误标 `domain-out`；`fast-deploy` 文件判定时注意是否仅记录为上游事实而非落地。

## 3. compact 行为要点

规则细节见脚本 docstring；执行要点：

- 仅当 `audit` 输出 `需评估 0`（含 `TRACKED=0`）、且本轮新水位**已写入 `台账.md`** 后才跑；
- 先 `--dry-run` 预览确认无阻断告警再实跑；
- `deferred` 行与 `tracked` 行永不被自动清除（含已删路径的 `deferred` 也保留）；若存在残留 `tracked` 或 `台账.md` 水位与 `--at` 不一致，`--dry-run` 输出 WARN，**实跑直接报错拒绝写盘（exit 2）**；
- blob sha 与水位不一致的 `applied` 行保留并 WARN——属更高 tip 或旧水位未刷新，先核对再动。

## 4. 已知「有意分叉」清单（superset 复核勿误报漏摘）

### 4.1 永久架构与口径分叉（不随版本过期）

1. 委外让步接收：`_execute_accept_concession_inbound` 对 `outsource_material_receipt_id` 关联检验单**跳过入库单生成**（防二次入账；上游会自动建采购入库）；
2. 金蝶撤回同步钩子本地 patch 化：`push_kingdee_*_withdraw` 测试中全部 stub，有意保留；
3. `tests/**/__init__.py` 包化：本地独有（解决同名测试冲突），上游没有；
4. `zh-CN.ts` 重复 updateLog key 已删，且非 `zh-CN` 五语（`en-US`/`zh-Hant`/`ja-JP`/`vi-VN`/`lo-LA`）按 `.cursor/rules/i18n-zh-cn-only.mdc` 默认不随摘（TSV 记 `superset`）；
5. `spoke-wheel` 免费行业应用口径：不取上游 `ind-spoke-wheel` 改名，永久分叉；
6. `invoice_settlement_policy.py`：上游强制租户粒度锁，本地保留请求模式优先+配置默认；
7. `orm_models*.py`/`models/__init__.py`：本地单文件注册表为上游双文件超集；
8. `scheduled_job_registry`：本地去掉 `warehouse_kingdee_alignment` preset，海尔上传 preset 不加回；
9. OO 发料专属桥接/模态：本地走 OWO 发料架构，不平行另建；
10. 销售出库本地服务端直建流 / `OutsourceIssueFormContent` 本地刻意精简追踪 / `warehouse_service` 库位不强制业务单据必填（no-op 保留）。

### 4.2 阶段性豁免 / 待拍板项（触及 REEVAL 时复查）

1. `dept_uuids` 多部门回填已移植完毕（`data_scope_service.py`/`data_scope_resolvers.py`），diff 只剩注释/格式差异即确认；
2. 4 个死页面副本（`production-execution/outsource-orders`、`outsource-work-orders`、`quality-management/iso-clauses`、`equipment-management/inspection`）：路由已重定向、上游已删、本地刻意保留待用户决策；
3. `menu_service` 本地已恒排除停用应用；`BasicLayout` `menu_permission_any_of`、`format.ts` `parseBySiteTimezone` 维持既有 `deferred`。

## 5. 复核方法（superset/漏摘复查）

```bash
git -C kuaigeyun-mes fetch gitee develop --filter=blob:none

# 单文件：上游 tip vs 本地工作区（- = 上游，+ = 本地；cherry-pick 冲突未提交时用）
git -C kuaigeyun-mes diff gitee/develop -- <upstream_path>
# 单文件：上游 tip vs 本地已提交 HEAD（不含工作区改动）
git -C kuaigeyun-mes diff gitee/develop HEAD -- <upstream_path>

# 上游窗口增量（普通 REEVAL）：
git -C kuaigeyun-mes diff <from> gitee/develop -- <path>
```

判定：`superset` 确认（note 追加「复核ok」）/ 漏摘 → 补摘改 `applied`（note 注明补摘日期）/ 语义分叉 → `deferred --note <冲突点>`。
前端复核技巧：diff 之外 grep「使用了但无定义/未 import」的标识符；可用 `npx tsc --noEmit`（既有基线错误忽略，只核对无本批新增）。

## 6. 命令速查（均标注工作目录，兼容 PowerShell 5.1 / bash）

### 6.1 拉取与只读对照仓（外层根仓执行）

```bash
git -C kuaigeyun-mes fetch gitee develop --filter=blob:none
git -C kuaigeyun-aoci pull --ff-only
git -C kuaigeyun-dist pull --ff-only

# 异常对齐（仅对应场景使用）：
git -C kuaigeyun-mes update-ref refs/remotes/gitee/develop FETCH_HEAD   # 上游 force-push 报 non-ff 时
git -C kuaigeyun-dist fetch origin develop                              # kuaigeyun-dist 上游 squash 历史报 non-ff 时
git -C kuaigeyun-dist reset --hard origin/develop                       # 仅限只读对照仓 kuaigeyun-dist
```

### 6.2 审计、雷达与落账（外层根仓执行）

```bash
python scripts/sync_upstream_audit.py audit --from <上轮水位> --to gitee/develop
python scripts/sync_upstream_audit.py seed --to gitee/develop <commit>...        # 按提交登记 tracked
python scripts/sync_upstream_audit.py record --to gitee/develop --verdict <v> [--note "..."] <path>...
python scripts/sync_upstream_audit.py compact --at <清零水位> --dry-run
python scripts/sync_upstream_audit.py compact --at <清零水位>

# PRO 六源雷达（信号落 .tmp/pro-reverse/，收口清理）
python scripts/pro_reverse_radar.py --from <上轮水位> --to gitee/develop --aoci-from <上轮aoci提交> --aoci-to HEAD

# 提交级清单与摘取
git -C kuaigeyun-mes log --oneline --no-merges <水位>..gitee/develop
git -C kuaigeyun-mes cherry -v <水位> gitee/develop                    # + = 未摘取提交
git -C kuaigeyun-mes cherry-pick -x <sha>
```

### 6.3 后端验证与契约扫描（在 `kuaigeyun-mes/riveredge-backend` 执行）

```bash
python -m py_compile <触及后端文件...>
uv run pyflakes <合并/splice后端文件...>
uv run ruff check --select F821,F811 <合并/splice后端文件...>
uv run pytest <聚焦测试路径> -x -q
uv run pytest                                                          # 批收尾里程碑全量

python scripts/sync_frontend_manifests_from_backend.py                 # 后端 manifest 镜像回前端（按需）
python scripts/scan_timezone_contract.py --fail-on high
python scripts/scan_permission_bypass.py --fail-on high
python scripts/scan_manifest_frontend_parity.py --fail-on high
```

### 6.4 前端验证与契约扫描（在 `kuaigeyun-mes/riveredge-frontend` 执行）

```bash
npx esbuild <触及前端文件> --format=esm                                # 单文件语法/转译冒烟（PowerShell 可重定向 | Out-Null）
npx tsc --noEmit                                                       # 核对触及文件无本批新增错误
python scripts/scan_unitable_row_cache.py --fail-on high
python scripts/scan_purchase_amount_contract.py --fail-on high
npm run build                                                          # 批收尾里程碑；dist 不入库
```

### 6.5 治理自检与规则索引同步（外层根仓执行）

```bash
python scripts/check_governance_consistency.py --sync-rules-index      # 增删改 .cursor/rules/ 或 .agents/skills/ 后必跑
python scripts/check_governance_consistency.py
```

## 7. 批次记录要素（写 `台账.md` 新批次时自检）

区间 `from..to`；提交数/路径数；verdict 计数；按簇列落地内容与保留的本地硬化；deferred 剩余项与依赖；domain-out 理由；实际跑过的验证命令与结果；用户决策项；已知边界/遗留。瘦身与归档节奏（近 5 轮、月滚 archive）见 SOP §6。

## 8. 上游测试本地化适配 taxonomy（R16 沉淀）

上游测试随 cherry-pick 落地后失败，按「真移植缺失 / 本地刻意硬化 / 测试环境差异」三分诊。属后两类时**适配测试、不动产品代码**，常见模式：

| 模式 | 判别 | 适配手法 |
|---|---|---|
| `create=True` 规则 | `patch.object(mod, "X")` 报 AttributeError 且 mod 从不引用 X | patch 加 `create=True`；但**必须先验证模块真实引用该符号**——投机打桩本身会制造失败（R16：早前自动插桩 24 处反噬） |
| `stock_document_guard` | 报 `DB configuration not initialised` 且 Traceback 经守卫 | 本地并发硬化（上游零引用），测试中旁路打桩 |
| `import_pro_attr` vs kuaicaiwu 直引 | 测试 patch `import_pro_attr`/optional-PRO 目标但本地无此机制 | 本地财务是 `apps.kuaicaiwu` **直引**，测试改 patch 直引目标（如 `allocate_payment_code`/`PaymentPullService`），保持命名空间口径一致 |
| 财务钩子打桩 | `InventoryCostService.on_*_confirmed` / `record_finance_accounting_event` 走入真实 ORM | AsyncMock 旁路（该测试验证过账而非财务事件时） |
| 夹具残缺 | 本地硬化路径要求真实 ORM 行必有字段（`operation_id`、行 `id`、入库头） | 补夹具字段走既有短路分支，最小扰动；幂等键含 `item.id` 的夹具必须给 id |
| 断言口径 | 本地硬化改 keyword-only（如 `_resolve_line_location_pair` 库位校验） | 断言从位置参数改 kwargs 口径 |

## 9. 杂交损伤排查启发式（merge/splice 后）

三方合并或 splice 回写过的文件，按此清单排查（pyflakes + 上游测试双验，细则 SOP §4.5/§6）：

1. `bulk_create`/行持久化整段丢失（循环构造了 rows 却从不落库——测试表现为查询为空）；
2. 循环头变量缺失（`for x in xs:` 被吞，体内引用 x 即 NameError）；
3. 类方法被降级为模块级函数或反之（缩进错乱，编译可过）；
4. 孤儿冲突标记 `<<<<<<<`/`>>>>>>>` 残留在字符串或注释区；
5. 重复 kwargs / 同名函数重复定义（后者静默遮蔽前者，pyflakes 报 redefinition）；
6. 多行语句（签名/调用/import 块）中间被插入新代码导致截断；
7. 模块级常量/import 被吞（`Material`、`DocumentStatus`、幂等键 idx 等）。

schema 半移植另有专项：上游 schema 字段 vs 本地 schema AST 对比，按「本地模型是否有对应列」分诊——有列未暴露 = 半移植必须补；无列 = 特性未移植，入 deferred 不盲补。
