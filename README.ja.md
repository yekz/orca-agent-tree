# Agent Tree · セッション / チーム / タスクツリー

**Command an army of agents from a single pane.**

[简体中文](README.zh.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Español](README.es.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [Türkçe](README.tr.md) · [Bahasa Indonesia](README.id.md) · [हिन्दी](README.hi.md) · [বাংলা](README.bn.md) · [العربية](README.ar.md) · [اردو](README.ur.md)

Orca のサイドバーでローカルの AI セッション、サブエージェント、タスクツリーをプロジェクト別に確認できます。

**Orca ≥ 1.4.311 · Python ≥ 3.10 · Windows**

![Agent Tree](media/cover.png)

## ハーネス連携

| 状態 | Harness |
| --- | --- |
| ローカルホスト | Orca |
| ✅ 対応済み | Codex Desktop · OpenCode · DeepSeek Harness (DSH) |
| 候補（未対応） | Claude Code · Gemini CLI · GitHub Copilot CLI · Cursor CLI · Qwen Code · Kimi Code CLI |

**PR 歓迎！** 読み取り専用のセッション一覧から始められます。リストにないハーネスも歓迎します。

[連携ガイド](CONTRIBUTING.md) · [PR テンプレート](.github/pull_request_template.md)

## [Agent Tree ↗](https://orca.dev/plugins/yekz/orca-agent-tree)

Python 3.10 以降を PATH に追加し、プラグインから Agent Tree をインストールします。ワーカーの権限を確認し、ツリーのアイコンを開きます。

```sh
orca plugin install yekz/orca-agent-tree@v1.1.0
```

## 実行の詳細

チームの人数で完了したメンバーを表示し、進捗バーでタスク、セッションでツール呼び出しを確認します。記録があればモデル名の後に推論強度とコンテキスト使用率が表示されます。

更新ボタン横の設定で、セッション名と同じ行に表示する Git ブランチ、ターン数とステップ数、出力速度（tok/s）を選択できます。

![セッション](media/overview.png)
![タスクツリー](media/tasks.png)
![実行の詳細](media/details.png)

> 4 秒ごとにローカルの記録を読み取ります。外部送信はありません。画面共有前に会話の抜粋を確認してください。

[新しいハーネスの追加 → PR](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT](LICENSE) · [Icons](NOTICE.md)
