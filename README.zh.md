# Agent Tree · 会话 / 团队 / 任务树

[简体中文](README.zh.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Español](README.es.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [Türkçe](README.tr.md) · [Bahasa Indonesia](README.id.md) · [हिन्दी](README.hi.md) · [বাংলা](README.bn.md) · [العربية](README.ar.md) · [اردو](README.ur.md)

**运筹方寸间，掌控千军势。**

*Command an army of agents from a single pane.*

在 Orca 侧栏按项目查看本机 AI 会话、子代理和任务树。

**Orca ≥ 1.4.311 · Python ≥ 3.10 · Windows**

![Agent Tree](media/cover.png)

## Harness 接入情况

| 状态 | Harness |
| --- | --- |
| 本机宿主 | Orca |
| ✅ 已接入 | Codex Desktop · OpenCode · DeepSeek Harness (DSH) |
| 待接入候选（尚未支持） | Claude Code · Gemini CLI · GitHub Copilot CLI · Cursor CLI · Qwen Code · Kimi Code CLI |

**欢迎 PR！** 可以从只读会话列表开始，也欢迎适配名单之外的 Harness。

[接入指南](CONTRIBUTING.md) · [PR 模板](.github/pull_request_template.md)

## [Agent Tree ↗](https://orca.dev/plugins/yekz/orca-agent-tree)

从插件市场安装 Agent Tree，阅读并批准受信任的工作进程权限，点击树形图标。请将 Python 3.10 或更高版本加入 PATH。

升级时需重新确认权限。插件通过 `workspace:read` 和 `agent:read` 列出工作区和终端代理，通过 `workspace:write` 切换工作区或聚焦现有终端。不会读取终端屏幕或发送命令。

执行中的会话在最右侧显示本轮用时，正文按可用高度展示本轮最近几段消息，支持 Markdown 和逐字渐显。高亮跟随 Orca 当前聊天，单独查看执行详情不会改变高亮。OpenCode 异常跟随原应用的已读状态，其他来源可在异常记录中单独标为已读。

### 数据范围

- Orca 只列出仍打开且有记录的聊天，按原生派工关系缩进显示。单击切换到对应标签，Shift + 单击查看详情。底部固定显示当前聊天。
- Codex Desktop 读取本机线程、父子关系与日志。OpenCode 读取 v2 数据库，在能唯一匹配时关联到 Orca 派工。
- DeepSeek Harness（DSH）提供目标、团队派工和任务树。安装 dsh-connect-credits 后可显示本地积分快照。
- 没有记录的字段会隐藏。进行中的会话超过五分钟无活动会标为待核实。内部数据库格式可能随版本变化。已在 Windows 本机验证，macOS 和 Linux 仍待实测。

若市场尚未收录，可以使用下面的 Git 安装命令。请先核对权限，在 Orca 主机上配置可信的 Python，修改 PATH 后重启 Orca。

```sh
orca plugin install yekz/orca-agent-tree@v1.2.2
```

## 执行详情

刷新按钮右侧的设置可开关和拖拽排序九项信息。Git 分支、轮数与步数、输出速度（tok/s）与会话标题同排显示。面板变窄时依次隐藏轮步数、速度、分支。

DSH 使用原生步骤和解码统计，OpenCode 按助手回复计步，速度按有流式时间的回复计算。分支优先读取工作树当前 HEAD，缺失时尝试读取 Codex 线程记录。

点击团队人数展开已完成的子代理，点击进度条查看任务，按住 Shift 点击会话查看工具调用。模型后的思考强度和上下文占用仅在有记录时出现。

![会话](media/overview.png)
![任务树](media/tasks.png)
![执行详情](media/details.png)

> 已配对的设备默认开启远程监控，可在设置中逐台关闭。插件会通过 Orca CLI 读取已配对主机的会话标题、状态和最新回复。仅 Windows 支持通过侧栏搜索跳转到唯一匹配的远程会话。

> 每 4 秒同步全量记录，执行中的 Orca 预览每 300 毫秒检查一次变化，可通过本机 Orca CLI 补齐生成中的聊天正文。实际延迟取决于宿主。屏幕可能显示对话片段，分享前请检查。

[接入新 Harness → PR](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT](LICENSE) · [Icons](NOTICE.md)
