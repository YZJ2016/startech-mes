# 快研发实验类单据（lab-request 试点）

做 **实验委托 / 待检看板 / 编制报告** 时先读本文。  
列表和抽屉从[规则路由](../../../../00.rules-index.md)进入，同时读取 [FormModal 契约](../../pc-ui/form-modal.md)与[新单据流程](../../../../../.agents/skills/new-document-page/SKILL.md)。本文记录实验单据联调要点。客户实施说明留在客户目录，不写入本契约。

**样板页**：`apps/kuaiplm/pages/lab-requests/index.tsx`

---

## 下一页开工前清单（复制勾选）

```
- [ ] 1. 读本页 + form-modal / unitable-list / new-document-page
- [ ] 2. 委托类型等系统字典：首帧中文（见「字典下拉」），禁止先闪英文码
- [ ] 3. 表单字段按功能分组；业务开关紧挨明细表上方（见「字段序」）
- [ ] 4. 一行高度的说明类字段用 ProFormTextArea rows:1，勿误改成 ProFormText
- [ ] 5. 人员类默认当前用户且可改（useCurrentUser + formatUserDisplayLabel）
- [ ] 6. 草稿保存 vs 提交审批：草稿不强制附件；提交才校验文件/链接
- [ ] 7. 多按钮弹窗：主按钮=用户高频「保存」；勿把「提交审批」做成唯一 primary 误触
- [ ] 8. 二次输入用 Modal，禁止 window.prompt
- [ ] 9. 撤销审核 → 回草稿（cancel_approval），禁止「已撤销」终态冒充可编辑
- [ ] 10. 非状态徽章 MarkerTag filled + 有区分色；流程态 StatusTag solid 右固定
- [ ] 11. 行操作序与文案走 uni-action 目录；报告类：编制 → 提交 → 批准…
- [ ] 12. 用户可见改动写 platformUpdateLog + 仅 zh-CN
```

---

## 字典下拉（血泪：先闪 `general`）

| 场景 | 真源 | 禁止 |
|------|------|------|
| 系统字典选项文案 | `systemDictionary.*.item.*.label` + `resolveSystemDictionaryValueLabel` | 未加载时用 value 当 label |
| 固定业务类型少选项（如委托类型） | 页面 `getDictionaryOptions` + 首帧用码表常量 + locale 种子；`ProFormSelect` | 仅靠 `DictionarySelect` 异步空 options 时只露出默认一项 |
| DictionarySelect 通用修复 | `resolvePendingLabel` → 系统字典 i18n（已进组件） | 页面再写一套 alias map |

固定类型码与后端一致（例：`iqc` / `rd` / `project_material` / `project_product` / `outsource` / `general`），**禁止**另起码表。

---

## FormModal 字段序（血泪：开关夹在表头中间）

整单竖序仍遵守 form-modal：**表头 → 明细 → 备注**。  
业务「是否要报告」等开关 **不是** 台账「启用」：放在 **明细表正上方**，并与同类开关并排。

推荐分组（实验委托试点）：

1. 单据识别：名称、类型、优先级、项目  
2. 组织人员：委托人、委托/检测部门  
3. 物料客商：物料、客户、供应商（费用承担紧挨客商）  
4. 计划样品：预计完成、数量、样品说明、提供样品  
5. 试验说明：试验项目、原由、特殊说明（`TextArea` `rows:1`）  
6. 交付开关：要报告 / 要反馈 / 收费（+金额）  
7. **试验项与标准**（`UniTableDetail`）→ 备注  

| 对 | 错 |
|----|----|
| 相似功能相邻；开关在明细前 | 开关插在数量与样品说明之间；说明用 `rows:2` 与邻行高度不一致 |
| 「一行高度的多行文本」= `ProFormTextArea` + `rows:1` | 用户说「一行」就改成 `ProFormText` |

`grid={false}` + 手写 `Row`/`Col`；明细在表头 Row **外**。

---

## 编制报告 / 附件类弹窗

| 动作 | 规则 |
|------|------|
| 保存草稿 | **不**强制文件/链接/标题；可先存后补 |
| 保存并提交审批 | 必须有 `report_file_uuid` 或可打开的 `report_url` |
| 已批准补传 | 才对「保存」强制文件；文案与提交校验分开 |
| 主按钮 | 默认 **保存草稿** 为 `type="primary"`；提交审批用次要按钮，减少误触 |
| 正式报告 | 以上传文件为准；标题/摘要不能冒充报告（提示框写清） |
| 按钮 | `htmlType="button"`；关闭时清 `reportTargetRef` |

后端：`save_report` 不校验附件；`submit_report` / `approve` 侧才要求有文档。

---

## 人员默认值

- 委托人：`useCurrentUser` + `formatUserDisplayLabel` 写入 `initialValues`；Select 仍可改选  
- 有部门名时可顺带预填委托部门；**禁止**锁死不可改  

---

## 列表 / 行操作 / 徽章

| 关注点 | 真源 | 禁止 |
|--------|------|------|
| 流程状态 | `StatusTag` + `lifecycle` 右固定 | 报告进度冒充实心流程态 |
| 类型 / 优先级 / 报告进度 | `MarkerTag` `filled` + 分色函数 | 全灰 `default`；类型用 solid |
| 行操作序 | `uni-action` 目录（编制报告 / 提交报告…） | 页面自写「提交」排在「编制」前 |
| 撤销 | 回 `draft` + 取消待审 | 落入 `revoked` 当可编辑 |
| 原因输入 | `Modal` + TextArea | `window.prompt` |
| 分段 | `ThemedSegmented` `size="medium"` + `surfaceBackground` | `small` 另占一行难看 |
| 行缓存 | `onTableDataChange` | `request` 内写 `tableRowsRef`（prefetch 冲掉） |

稀疏列表请求中滚动条：跟 `uniTableScrollPolicy` / in-flight natural，勿页面再补丁。

---

## 权限与类型分支

- 权限码：`kuaiplm:lab-request:{action}`，与 manifest 一致；审核勿用 `update` 冒充  
- 可见字段：`resolveLabRequestFieldVisibility(business_type)`（或下页等价表）；**禁止**页面散落 `if (type===)` 双路径  
- 研发委托 `rd`：提交后走 **待经理审核** 再进实验室待受理  

---

## 平台更新日志

每项用户可见改动：`platformUpdateLog.ts` 头部一条 + 仅 `zh-CN` `pages.dashboard.updateLog.entries.{id}.*`。  
禁止把客户公司名或客户代号写入本日志。

---

## 与总契约的边界

| 已有正文 | 本文不重复 |
|------------|------------|
| [UniTable 列表](../../pc-ui/unitable-list.md) | 三桶列宽、scroll.x、操作列实测 |
| [FormModal](../../pc-ui/form-modal.md) | grid/Alert/明细裁切、备注启用竖序总规则 |
| [新单据流程](../../../../../.agents/skills/new-document-page/SKILL.md) | 审计人名、工具栏「新建XXX」、选中开抽屉 |
| [开发与交付](../../../../05.manuals/08.development-delivery.md) | 读侧补丁、alias、双路径 |

本文只补：字典首帧、报告草稿策略、开关分组、实验委托样板路径。

---

## 反模式速查

| ❌ | ✅ |
|----|----|
| DictionarySelect 空 options 只显示默认码 | 首帧 locale 种子或 pending i18n label |
| 用户点蓝色「提交审批」却以为在保存 | 草稿做 primary |
| 报告草稿也红星必填文件 | 仅提交/补传必填 |
| 撤销 → 已撤销 | 撤销 → 草稿 |
| 原因用浏览器 prompt | Modal |
| 徽章全灰 | 类型/优先级分色 MarkerTag |
| 说明字段改 ProFormText | `TextArea` `rows:1` |
| 只改代码不写更新日志 | 用户可见改动写入平台更新日志 |
