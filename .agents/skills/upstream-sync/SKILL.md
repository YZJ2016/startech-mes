---
name: upstream-sync
description: Use when 用户要求从快格云工作台摘取指定日期的更新日志并写成本地需求文档；仅当用户明确要求时顺便核查本地源码覆盖。
---

# 快格云上游发布采集

从[快格云工作台](https://kuaigeyun.com/system/dashboard/workplace)右下角「更新日志 → 全部」摘取指定日期的新内容，写成本地需求文档。

## 默认流程（采集 → 需求文档）

1. **确认日期并抓取日志**：确认目标日期（支持单日或多日 `YYYY-MM-DD`），从外层根仓运行（兼容 macOS 与 Windows，优先使用 Playwright 自带无头 Chromium）：
   ```bash
   node .agents/skills/upstream-sync/scripts/read-log.cjs YYYY-MM-DD [YYYY-MM-DD ...]
   ```
   脚本已内置登录凭据（也可通过 `KUAIGEYUN_USERNAME` / `KUAIGEYUN_PASSWORD` 环境变量覆盖），无需额外配置。若因网络、强制改密、人工验证或凭据失效受阻，直接说明阻塞原因，不反复重试，也不在文档或报告中输出凭据。
2. **落盘需求文档**：每天一份，写入 `docs/02.requirements/NN.upstream-release-YYYY-MM-DD.md`（序号接目录已有最大 `NN`；同日已有文档则直接更新原文件）。文档包含：
   - 来源链接、采集日期、目标发布日期、条目总数与分类统计（如优化/修复）
   - 按网页原始顺序编号的条目清单（如 `14-01`）：编号、类型、标题、完整说明（保留例外与条件）
3. **到此交付**：汇报生成的文档路径、各日条目总数与分类统计，以及任何未取得或截断的日期。**默认不查本地源码，也不进入代码实现。**

## 可选：核查本地覆盖

仅当用户**明确要求**对照本地代码或输出缺口（gap）清单时，按 [SOP](../../../docs/06.upstream-sync/SOP.md#2-可选本地覆盖核查) 补充本地基线、逐条代码证据与覆盖状态判定。
