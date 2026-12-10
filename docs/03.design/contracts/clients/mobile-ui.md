# 移动端 uni-app x UI 底线契约

编辑 `kuaigeyun-client/riveredge-app-mobile/`（uni-app x，`.uvue` / `.uts`）页面与组件时遵守：

## 1. 底栏操作按钮

- 详情 / 确认 / 执行页底部操作栏按钮须**等宽均分或按标准底部操作条组件铺满**，禁止出现孤立内容宽按钮左对齐或边距错乱。
- 复用 `shared/ui/` 与 `uni_modules/uni-ui-x` 既有组件骨架，禁止为单页另造平行底栏样式。

## 2. 中文文本禁裁切

- 任何可见中文标题、状态标签、按钮文案与列表摘要，**禁止末字被裁切、折行半截或溢出重叠**。
- 在 Flex 横向行布局中，容器应显式预留收缩/换行边界，避免固定窄宽导致短中文被截断。

## 3. 交付自检

- 改动后运行 `kuaigeyun-client/riveredge-app-mobile/tests/` 下对应 `.test.cjs` 单测（若有），并核对窄屏下的底栏与中文显示。
