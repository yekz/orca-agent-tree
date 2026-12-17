## Change · 变更

What changes for users? Which harness, versions and operating systems did you test?

## Data mapping · 数据映射

List the local paths, tables and fields read. Explain session IDs, parent links, status, effort, context, refresh cost and unavailable fields. Mark irrelevant questions N/A.

## Checks · 验证

- [ ] Synthetic fixtures only. No real logs, messages, tokens, balances or personal paths.
- [ ] Missing or incompatible sources leave other adapters usable.
- [ ] Tested multiple turns, parent links, completion, refresh ordering and missing metadata.
- [ ] Updated language strings, README coverage and icon attribution if needed.
- [ ] Included test results, Orca validation output and any limitations.

Attach synthetic screenshots for visual changes. Please omit credit information.

## Acceptance results · 接入验收结果

[Criteria / 验收标准](../CONTRIBUTING.md#acceptance--接入验收) · One row per tested entry point and environment. B1–B7 must pass before claiming session support. Every advertised capability must pass separately.

使用 PASS / FAIL / UNTESTED / UNSUPPORTED。未测不算通过。不支持写明原因及 README 范围。提交前替换示例行，按桌面端、CLI、Orca 代发和远程分别填写。

| Entry / 入口 | OS、宿主、来源版本、实际加载的构建 | B1 发现 | B2 展示 | B3 图标 | B4 隔离 | B5 回归 | B6 身份与隐私 | B7 边界 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Desktop | | | | | | | | |

| Entry / 入口 | F1 正文 | F2 状态与树 | F3a 唤起 | F3b 定位 | F3c 失败与竞争 | F4 渠道与模型 | F5 指标 | F6 多入口 | F7 配套插件 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Desktop | | | | | | | | | |

### Evidence · 验收证据

- **基础**　合成步骤、预期与实际节点数、显示延迟、数据上限、快照大小、测试结果及与旧版本的差异。
- **导航**　按入口记录冷启动、后台、最小化的重复结果。从不同会话开始，记录点击的小箭头、前台验证和目标 ID 比对结论。用 A/B/C 代称，主会话与子代理分开写。
- **渠道**　同模型不同渠道、窄栏计时器和隐藏设置的实测结果。
- **配套插件**　版本、安装来源、仅按设置页完成首次配置的结果、断线与卸载后的行为。
- **限制**　逐项列出失败复现步骤、未测环境、不支持原因及对外说明。只附合成或脱敏证据。
