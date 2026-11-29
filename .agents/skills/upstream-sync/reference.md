# upstream-sync 参考速查

判定口径与细则的唯一维护点是 [docs/06.upstream-sync/SOP.md](../../../docs/06.upstream-sync/SOP.md)；本文件只收录 SOP **没有**的执行速查与历史经验，不与 SOP 重复维护。

## 1. SOP 章节路由（细则一律回 SOP，不在此复制）

| 主题 | 真源 |
|------|------|
| 9 PRO 应用 + 5 行业包映射表（本地定位与同步策略） | SOP §5 表格 |
| 六源逆向推理证据链（测试/迁移/AOCI/dist/文案/本地底座）与 dist 孤证禁令 | SOP §5.1 |
| L1/L2/L3 可复刻性分级与「先清单后动手」 | SOP §5.2 |
| 三区分类处置（绿/黄/红）与多选项交用户 | SOP §2 |
| TSV 判定口径与 4 条防漏红线 | SOP §3 |
| 落地顺序、迁移号避让、只读预审并行、临时工作区 | SOP §4 |
| 分层验证、台账瘦身归档、双仓提交原子顺序 | SOP §6 |

## 2. AUTO_DOMAIN_OUT 规则（真源=脚本，勿在此维护清单）

`scripts/sync_upstream_audit.py` 的 `AUTO_DOMAIN_OUT_PREFIXES` / `AUTO_DOMAIN_OUT_EXACT` / `AUTO_DOMAIN_OUT_REGEXES` 是唯一清单；命中即 `SKIP[rule-out]` 无需入册。
**注意聚类误划**（历史踩坑）：海尔域提交内 `core` 侧 NAS/超时中间件改动是**通用件**，别因同提交聚类误标 domain-out；fast-deploy 文件判定时注意是否仅记录为上游事实而非落地。

## 3. compact 行为要点

规则细节见脚本 docstring；执行要点：

- 先 `--dry-run` 预览再实跑；
- `deferred` 行永不清（含已删路径的 deferred 也保留）；
- blob sha 与水位不一致的 `applied` 行保留并 WARN——属更高 tip 或旧水位未刷新，先核对再动；
- 仅当 `audit` 输出 `需评估 0` 且水位已写入 `台账.md` 后才跑。

## 4. 已知「有意分叉」清单（superset 复核勿误报漏摘）

1. 委外让步接收：`_execute_accept_concession_inbound` 对 `outsource_material_receipt_id` 关联检验单**跳过入库单生成**（防二次入账；上游会自动建采购入库）；
2. 金蝶撤回同步钩子本地 patch 化：`push_kingdee_*_withdraw` 测试中全部 stub，有意保留；
3. `dept_uuids` 多部门回填已移植完毕（`data_scope_service.py`/`data_scope_resolvers.py`），diff 只剩注释/格式差异即确认；
4. `tests/**/__init__.py` 包化：本地独有（解决同名测试冲突），上游没有；
5. `zh-CN.ts` 重复 updateLog key 已删：本地比上游少重复条目是正常清理；
6. 4 个死页面副本（`production-execution/outsource-orders`、`outsource-work-orders`、`quality-management/iso-clauses`、`equipment-management/inspection`）：路由已重定向、上游已删、本地刻意保留待用户决策；
7. `spoke-wheel` 免费行业应用口径：不取上游 `ind-spoke-wheel` 改名，永久分叉；
8. `invoice_settlement_policy.py`：上游强制租户粒度锁，本地保留请求模式优先+配置默认；
9. `orm_models*.py`/`models/__init__.py`：本地单文件注册表为上游双文件超集；
10. `scheduled_job_registry`：本地去掉 `warehouse_kingdee_alignment` preset，海尔上传 preset 不加回；
11. OO 发料专属桥接/模态：本地走 OWO 发料架构，不平行另建；
12. 销售出库本地服务端直建流 / `OutsourceIssueFormContent` 本地刻意精简追踪；
13. `menu_service` 本地已恒排除停用应用；`BasicLayout` `menu_permission_any_of`、`format.ts` `parseBySiteTimezone` 维持既有 deferred。

## 5. 复核方法（superset/漏摘复查）

```bash
git -C kuaigeyun-mes fetch gitee
# 单文件：上游 tip vs 本地
git -C kuaigeyun-mes diff gitee/develop -- <upstream_path>          # - = 上游 + = 本地
git -C kuaigeyun-mes show gitee/develop:<upstream_path> | diff - kuaigeyun-mes/<upstream_path>
# 上游增量：
git -C kuaigeyun-mes diff <from> gitee/develop -- <path>
```

判定：`superset` 确认（note 追加「复核ok」）/ 漏摘 → 补摘改 `applied`（note 注明补摘日期）/ 语义分叉 → `deferred --note <冲突点>`。
前端复核技巧：diff 之外 grep「使用了但无定义/未 import」的标识符；可用 `npx tsc --noEmit`（既有基线错误忽略）。

## 6. 命令速查（外层根仓执行）

```bash
# 拉取
git -C kuaigeyun-mes fetch gitee develop --filter=blob:none
git -C kuaigeyun-aoci pull --ff-only && git -C kuaigeyun-dist pull --ff-only
git -C kuaigeyun-mes update-ref refs/remotes/gitee/develop FETCH_HEAD   # 上游 force-push non-ff 时

# 审计与落账
python3 scripts/sync_upstream_audit.py audit --from <上轮水位> --to gitee/develop
python3 scripts/sync_upstream_audit.py seed  --to gitee/develop <commit>...        # 按提交登记 tracked
python3 scripts/sync_upstream_audit.py record --to gitee/develop --verdict <v> [--note "..."] <path>...
python3 scripts/sync_upstream_audit.py compact --at <清零水位> [--dry-run]

# PRO 雷达（信号落 .tmp/pro-reverse/，收口清理）
python3 scripts/pro_reverse_radar.py --from <上轮水位> --to gitee/develop [--aoci-from X --aoci-to Y] [--no-write]

# 提交级清单与摘取
git -C kuaigeyun-mes log --oneline --no-merges <水位>..gitee/develop
git -C kuaigeyun-mes cherry -v <水位> gitee/develop                    # + = 未摘取提交
git -C kuaigeyun-mes cherry-pick -x <sha>

# 验证（kuaigeyun-mes/ 内）
cd riveredge-backend && uv run pytest <聚焦路径> -x -q
cd riveredge-backend && python3 scripts/scan_timezone_contract.py --fail-on high
cd riveredge-backend && python3 scripts/scan_permission_bypass.py --fail-on high
cd riveredge-backend && python3 scripts/scan_purchase_amount_contract.py --fail-on high
cd riveredge-backend && python3 scripts/scan_manifest_frontend_parity.py
cd riveredge-frontend && python3 scripts/scan_unitable_row_cache.py --fail-on high
cd riveredge-frontend && npm run build                                # 批收尾里程碑；dist 不入库

# 治理自检（根仓）
python3 scripts/check_governance_consistency.py
```

## 7. 批次记录要素（写 `台账.md` 新批次时自检）

区间 `from..to`；提交数/路径数；verdict 计数；按簇列落地内容与保留的本地硬化；deferred 剩余项与依赖；domain-out 理由；实际跑过的验证命令与结果；用户决策项；已知边界/遗留。瘦身与归档节奏（近 5 轮、月滚 archive）见 SOP §6。
