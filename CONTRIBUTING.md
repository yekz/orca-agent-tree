# Add a harness · 接入新的 Harness

Agent Tree reads Orca directly. The three external integrations are Codex Desktop, OpenCode and DeepSeek Harness. Each exposes different data. A new integration can start with sessions alone.

## 中文快速上手

1. Fork 仓库，从 main 建分支，例如 `feat/demo-harness`。一个 PR 接入一个来源。写清测试过的版本、系统、数据目录、表和字段。
2. 照 [可运行样例](tests/test_adapter.py) 的 `sample()` 编写 `demo_watch.py`，提供无参数的 `collect()`，返回下面的记录列表。没有安装时返回空列表，数据库用只读模式。不要启动目标应用、上传数据或读取凭据。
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

## Verification · 验证

```sh
python -B -m unittest discover -s tests -v
node --check worker.mjs
node --test tests/terminal.test.mjs
node --input-type=module --check < panel.js
orca plugin validate .
orca plugin check .
```

Run with Python 3.10+, Node 22.14+ and Orca 1.4.311+. Add synthetic fixtures for missing, empty, corrupt and active data, multi-turn grouping, orphaned agents, status changes and any optional fields. Confirm light and dark themes at narrow widths and ensure expanded teams stay open across refreshes. Use the [pull request template](.github/pull_request_template.md) and target main. No release tag is needed for a contribution.
