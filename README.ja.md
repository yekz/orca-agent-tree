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
| ✅ 対応済み | Codex Desktop · OpenCode · DeepSeek Harness (DSH) · Antigravity Desktop · Trae CLI · Qoder CLI |
| 候補（未対応） | Claude Code · Gemini CLI · GitHub Copilot CLI · Cursor CLI · Qwen Code · Kimi Code CLI |

**PR 歓迎！** 読み取り専用のセッション一覧から始められます。リストにないハーネスも歓迎します。

[連携ガイド](CONTRIBUTING.md) · [PR テンプレート](.github/pull_request_template.md)

## [Agent Tree ↗](https://orca.dev/plugins/yekz/orca-agent-tree)

Python 3.10 以降を PATH に追加し、プラグインから Agent Tree をインストールします。ワーカーの権限を確認し、ツリーのアイコンを開きます。

```sh
orca plugin install yekz/orca-agent-tree@v1.3.2
```

## 実行の詳細

チームの人数で完了したメンバーを表示し、進捗バーでタスク、セッションでツール呼び出しを確認します。記録があればモデル名の後に推論強度とコンテキスト使用率が表示されます。

更新ボタン横の設定で、セッション名と同じ行に表示する Git ブランチ、ターン数とステップ数、出力速度（tok/s）を選択できます。

![セッション](media/overview.png)
![タスクツリー](media/tasks.png)
![実行の詳細](media/details.png)

> 4 秒ごとにローカルの記録を読み取ります。外部送信はありません。画面共有前に会話の抜粋を確認してください。

## DSH 連携プラグイン（任意）

独立プロジェクト `dsh-agent-tree` をインストールすると、DSH セッション行の右側の小さい矢印から該当セッションを開けます。インストールしなくても DSH のセッション、目標、チーム、タスクツリーの監視は継続します。このパッケージはまだ npm やプラグインマーケットに公開されておらず、公開リポジトリに個人のローカルパスは含めません。手順は DSH 0.3.0 で確認済みです。

```sh
# DSH 0.3.0 local directory; use --profile desktop for the desktop profile
dsh plugin --profile web add link:<local dsh-agent-tree folder> -w
# or after npm pack in the local project, install the .tgz without link:
dsh plugin --profile web add <local dsh-agent-tree-0.1.0.tgz> -w
```

1. **有効化**：新しくインストールしたバンドルは既定で有効です。DSH の「プラグイン」で `dsh-agent-tree` がオンになっているか確認し、必要なら「今すぐ有効化」を押します。
2. **再読み込み**：HMR が有効なら自動で反映されます。それ以外は DSH を再起動（デスクトップアプリは開き直し）します。
3. **オンライン確認**：Agent Tree を更新して設定を開き、「DSH 連携プラグイン」に「オンライン」とバージョンが表示されることを確認します。
4. **矢印テスト**：DSH を展開し、セッション行にマウスを置いて右側の矢印をクリックすると、DSH がそのセッションに切り替わります。

状態：`ready` オンライン（`status.json` がプロトコル v1、`ready` が真で 6 秒以内に更新）、`offline` オフライン、`missing` 未インストール、`incompatible` 非対応。失敗時は DSH 向けの案内と復旧手順が出ます。連携プラグインは既存セッションの移動だけを行い、アーカイブ解除や新規作成はしません。DSH のプラグイン画面で無効化するか `dsh plugin --profile web remove dsh-agent-tree -w` で削除しても基本の監視は止まりません。

通信は `$DSH_HOME/dsh-agent-tree`（既定 `~/.dsh/dsh-agent-tree`）配下のローカルファイル IPC のみです。待受ポート、鍵、チャット本文はありません。プロトコル v1 の `request.json` には 32 文字のランダム nonce、Unix ミリ秒時刻、元のセッション ID と親 ID だけが入ります。サーバーは 8 秒以内の新鮮で正当な要求のみ処理し、リプレイを拒否し、最新の要求を優先して UTF-8 JSON を一時ファイルで原子的に置き換えます。

[新しいハーネスの追加 → PR](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT](LICENSE) · [Icons](NOTICE.md)
