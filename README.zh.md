# Agent Tree · 会话 / 团队 / 任务树

[简体中文](README.zh.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Español](README.es.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [Türkçe](README.tr.md) · [Bahasa Indonesia](README.id.md) · [हिन्दी](README.hi.md) · [বাংলা](README.bn.md) · [العربية](README.ar.md) · [اردو](README.ur.md)

在 Orca 侧栏按项目查看本机 AI 会话、子代理和任务树。

**Orca ≥ 1.4.311 · Python ≥ 3.10 · Windows**
Orca · Codex Desktop · OpenCode · DeepSeek Harness (DSH)

![Agent Tree](media/cover.png)

## [Agent Tree ↗](https://www.onorca.dev/plugins/yekz/orca-agent-tree)

从插件市场安装 Agent Tree，阅读并批准受信任的工作进程权限，点击树形图标。请将 Python 3.10 或更高版本加入 PATH。

### 数据范围

- Orca 合并最近轮次，底部固定显示最近保存的活动聊天。Codex 线程可补充模型信息。
- Codex Desktop 读取本机线程、父子关系与日志。OpenCode 读取 v2 数据库，在能唯一匹配时关联到 Orca 派工。
- DeepSeek Harness（DSH）提供目标、团队派工和任务树。安装 dsh-connect-credits 后可显示本地积分快照。
- 没有记录的字段会隐藏。进行中的会话超过五分钟无活动会标为待核实。内部数据库格式可能随版本变化。已在 Windows 本机验证，macOS 和 Linux 仍待实测。

若市场尚未收录，可以使用下面的 Git 安装命令。请先核对权限，在 Orca 主机上配置可信的 Python，修改 PATH 后重启 Orca。

```sh
orca plugin install yekz/orca-agent-tree@v1.0.0
```

## 执行详情

点击团队人数展开已完成的子代理，点击进度条查看任务，点击会话查看工具调用。模型后的思考强度和上下文占用仅在有记录时出现。

![会话](media/overview.png)
![任务树](media/tasks.png)
![执行详情](media/details.png)

> 每 4 秒读取本机记录，不上传数据。屏幕可能显示对话片段，分享前请检查。

[接入新 Harness → PR](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT](LICENSE) · [Icons](NOTICE.md)
