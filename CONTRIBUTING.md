# Add a harness · 接入新的 Harness

Agent Tree reads Orca directly. External integrations include Codex Desktop, OpenCode, DeepSeek Harness, Antigravity Desktop, Trae CLI and Qoder CLI. Each exposes different data. A new integration can start with sessions alone.

## 中文快速上手

1. Fork 仓库，从 main 建分支，例如 `feat/demo-harness`。一个 PR 接入一个来源。写清测试过的版本、系统、数据目录、表和字段。
2. 照 [可运行样例](tests/test_adapter.py) 的 `sample()` 编写 `demo_watch.py`，提供无参数的 `collect()`，返回下面的记录列表。没有安装时返回空列表，数据库用只读模式。后台采集不得启动目标应用、上传数据或读取凭据。仅在用户明确点击导航控件时才可唤起目标应用。
3. 在 [collect_tree.py](collect_tree.py) 的 `ADAPTERS` 元组添加 `"demo_watch"`。会话按 source 和 sid 合并，子代理的 parent 指向原始父记录 id。缺少父记录则作为根节点。不要自己按标题猜关系。
4. 在 [panel.js](panel.js) 的 `ranks` 追加名称，有授权图标时再注册到 `apps` 并更新 NOTICE。新文案补齐 [15 种语言](languages.js)。模型、思考强度和上下文没有数据就省略。只在中文界面翻译思考强度。
5. 提交合成数据测试，验证未安装、空记录、损坏记录、多轮合并、父子关系和状态变化。运行下方命令。更新 README 的支持范围，按 [模板](.github/pull_request_template.md) 发 PR，禁止附上真实聊天、日志、数据库、账户或积分截图。

## Adapter contract

Fork the repository and branch from main. Implement a root-level Python module such as `demo_watch.py` with a no-argument `collect()` returning an iterable of dictionaries. Add its module name to `ADAPTERS` in collect_tree.py. The loader is static. Do not discover or execute files from monitored projects. Use only the standard library.

```python
def collect():
    # Replace the example with bounded, read-only queries. Return [] if absent.
    return [dict(id="demo:turn-1", sid="session-1", source="Demo", parent=None,
                 title="Search", project="atlas", workspace="/demo/atlas",
                 start=1730000000000, last=1730000005000, status="completed",
                 model="example", detail="", logs=[], count=0)]
```

| Field | Contract |
| --- | --- |
| id, sid, source | Unique namespaced turn ID, stable session ID, stable display name. Use the same sid for every turn in one session. |
| parent | Raw parent turn ID, or None. Never infer links by title alone. |
| start, last | Unix milliseconds. Keep start stable across refreshes. |
| status | running, completed, failed, interrupted, idle or unknown. Activity older than five minutes loses running status. |
| project, workspace | Display label and stable workspace key. The aggregator hashes the key for the panel. |
| title, detail, model, count, logs | Short sanitized strings, numeric tool count and a bounded list of {time, name, state}. Never include raw command arguments or tool output. |
| Optional | effort is the original effort level. context uses usedTokens and windowTokens. preview is a short assistant excerpt for active sessions. See progress.py for goals and trees. |

Use SQLite URI mode=ro with a short timeout. Skip malformed records individually and return an empty list if the app is absent. Avoid full log rescans on each four-second refresh. Keep unavailable values absent. Add the display name to ranks in panel.js, register any licensed mark in apps and document attribution. Translate new labels in languages.js and update relevant READMEs.

## Acceptance · 接入验收

每个入口单独验收。桌面端、CLI、Orca 代发、远程主机分别列行。一个入口跑通不能证明其他入口可用。基础项全部通过才能写「会话列表已接入」。声明支持的扩展能力也必须逐项通过。未测写「待验证」，失败附复现步骤，缺少上游数据写「不支持」并同步 README。未测或失败不能标通过。

Test each entry point separately. All baseline checks must pass on the installed build before claiming session support. Verify every advertised feature. Record untested, failed and unsupported cases separately in the PR.

| 编号 | 操作 | 通过条件 |
| --- | --- | --- |
| B1 发现 | 记录宿主、来源版本、系统、插件加载路径和构建标识。在目标应用原生入口新建两条同名合成会话，再给第一条追问 | 索引写入后两个正常刷新周期内，采集结果、worker 快照、已安装面板「会话」都出现两个不同 ID。追问只更新原节点，不重复、不串话 |
| B2 展示 | 清空筛选，搜索标题和来源，展开分组，刷新两次并重载插件 | 来源、项目、标题、时间与原应用一致。排序更新，展开状态跨刷新保留，重载后无重复。确认默认筛选能否看见并写明入口 |
| B3 图标 | 在浅色、深色和窄侧栏检查来源标题及适用的引擎标识，模拟未注册图标 | 实际安装包包含资源，图标清晰、无破图，缺图仍有名称。NOTICE 记录来源与许可 |
| B4 隔离 | 用合成库覆盖未安装、空库、锁库、坏行、字段缺失和归档，恢复后刷新 | 不创建或修改源库。坏行不影响好行，来源故障不阻塞其他来源。恢复后可见，归档按声明处理。记录查询上限和刷新耗时 |
| B5 回归 | 运行下方命令，检查已有来源和安装日志 | 测试通过，包内有适配器和资源，当前运行的是新构建。提交脱敏结果，不上传真实对话 |
| B6 身份与隐私 | 在两个工作区创建同名会话，重命名其中一条，重启来源并刷新。用合成密钥、链接和 HTML 测试 | 标识稳定，跨实例不串话，标题变化不生成副本。面板、日志、错误和 PR 证据不泄露凭据，不执行外部内容。采集期间应用保持原运行状态 |
| B7 数据边界 | 准备超过查询上限的合成数据，更新较旧记录，覆盖秒、毫秒或纳秒等来源实际格式 | 记录查询窗口、截断规则、冷启动和连续刷新耗时、快照大小。时间单位正确，不以最近修改时间冒充创建时间。旧记录重新活跃后按声明可见，超限不拖垮其他来源 |

### 按能力验收 · Feature checks

仅对声明的能力要求通过。部分支持要明确边界，例如「仅唤起应用」「仅限已展开侧栏的主会话」。同一组中有不同结果时拆行记录。保留未测项，不能用其他入口、模拟测试或源码推断代替安装版实测。

| 编号 | 操作 | 通过条件 |
| --- | --- | --- |
| F1 正文 | 连发两轮，中途追问。覆盖中文、换行、代码、HTML 字面量、连续代理消息和切换会话 | 用户气泡靠右，代理分段清楚且紧凑。流式和历史顺序一致，不丢失、不重复、不串话，截断范围写明 |
| F2 状态与树 | 运行、等待、完成、中断、失败、超时恢复；父子、孤儿、循环引用 | 各筛选计数正确，完成后离开执行中。缺状态不虚报运行或异常，父子归属正确，无环 |
| F3a 应用唤起 | 在已安装面板点击实际小箭头。分别从未启动、后台、最小化开始，每种重复两次 | 恢复并确认目标应用窗口在前台。仅调用启动函数、进程存在或收到请求回执均不算通过 |
| F3b 会话定位 | 先停在不同会话 A，点击 B 的箭头，再从 B 返回 A。覆盖同名、跨工作区、折叠分组，主会话与子代理分别记录 | 核对目标应用当前选中的原生 ID 或唯一会话链接及前台窗口。只打开首页、原本就在 B、仅按标题推断均不算通过 |
| F3c 失败与竞争 | 测试归档、删除、歧义目标、应用无响应和快速 A→B→C。模拟过期、乱序或错误 ID 回执 | 不误跳、不自动解档，失败有可理解提示。最后一次有效请求生效，旧请求不能覆盖结果，超时后能重试 |
| F4 渠道与模型 | 同一模型经两条渠道，分别验证原生、Orca 代发和适用的远程入口。覆盖结构化值、provider/model、provider / model、只有模型；打开计时器，在窄栏及固定区检查并切换字段设置 | 渠道与模型分别正确，不能仅凭模型反推渠道。开启时渠道可辨，缩略可查全名，计时器不挤掉渠道；关闭后重载仍隐藏。切换渠道后正确刷新 |
| F5 指标 | 对照原应用的思考强度、上下文、用量、进度，分别覆盖零值、未知、估算和跨轮刷新 | 数值、单位、作用范围一致。估算有标记，未知不填零。各指标单独给结论 |
| F6 多入口 | 同一原生会话同时出现在宿主和原生来源，再构造不同主机或账号复用相同短 ID | 有可靠关联时合并并保留渠道、父子和跳转目标；不同实例不误合并，断开一端后另一端仍可用 |
| F7 配套插件 | 在未安装环境仅按设置页完成获取、安装、启用、重载、验证；再测离线、版本不兼容、重连、卸载 | 说明实际可用，状态随连接变化，错误给出恢复步骤。移除配套插件不影响基础监控。核对通信仅限本机、只接受合法导航请求、拒绝重放，不传对话或凭据 |

**判定示例**　点击箭头能唤起窗口但仍停在 A，若已完成所有启动场景，可记 F3a PASS、F3b FAIL。尚未实测定位则记 UNTESTED。只支持唤起且没有承诺定位，记 F3b UNSUPPORTED，按钮和 README 须明确写「打开应用」。

Record launch and exact session selection separately. Start on another conversation, click the installed panel action, and verify both the foreground window and the selected native ID. Include provider visibility, optional bridge setup and recovery when applicable.

## Verification · 验证

```sh
python -B -m unittest discover -s tests -v
node --check worker.mjs
node --test tests/*.test.mjs
node --input-type=module --check < panel.js
orca plugin validate .
orca plugin check .
```

PowerShell 下将面板语法检查替换为 `Get-Content -Raw -Encoding utf8 panel.js | node --input-type=module --check`。Orca 的静态检查不能代替实际面板操作。

Run with Python 3.10+, Node 22.14+ and Orca 1.4.311+. Add synthetic fixtures for missing, empty, corrupt and active data, multi-turn grouping, orphaned agents, status changes and any optional fields. Confirm light and dark themes at narrow widths and ensure expanded teams stay open across refreshes. Use the [pull request template](.github/pull_request_template.md) and target main. No release tag is needed for a contribution.
