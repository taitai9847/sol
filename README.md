# sol

Claude Code と Codex で、調査・計画・実装・検証を進めるスキル集です。[初心者向け利用解説書](docs/guide.html) をブラウザで開くと、環境を切り替えて入力例を確認できます。

## 導入

macOS / Linux、Git、Python 3.9 以上と使いたいホストを用意します。sol のルートで必要な行だけ実行してください。

```sh
sh scripts/install.sh codex
sh scripts/install.sh claude
```

Codex は dist/codex を生成し ~/.agents/skills/ にリンクします。sol フォルダを保持してください。Claude Code はローカルの sol-local を登録します。新しいセッションを対象プロジェクトで開き、Codex は `$sol-doctor`、Claude Code は `/sol:doctor` から始めます。登録後の更新・解除は上記コマンドの末尾に `update` または `remove` を追加。Claude の配布元の解除は `claude plugin marketplace remove sol-local` です。

## 使い方

- 調べるなら `$sol-how 起動処理を説明して。変更不要。`
- 直すなら `$sol-go スクロールがずれる。再現して、直して、検証して。`
- 新規開発は kickoff → 必要なら design → build --dry-run → build。計画と承認内容を人が確認します。build は Git コミットと並列ブランチの統合を行います。PR の最終マージは人が行います。
- build の進捗は .sol/state.json。中断時は status → resume。3回失敗すると停止します。原因を解消後に retry T番号。旧版からの変更は [更新履歴](CHANGELOG.md) を参照。

## コマンド一覧

<!-- catalog -->
| 目的 | Claude Code | Codex |
|---|---|---|
| 使い方を相談 | `/sol:help` | `$sol-help` |
| 環境診断 | `/sol:doctor` | `$sol-doctor` |
| 役割別のモデル設定 | `/sol:setup-sol` | `$sol-setup-sol` |
| 仕組みを調査 | `/sol:how` | `$sol-how` |
| 履歴から理由を調査 | `/sol:why` | `$sol-why` |
| 日常の開発 | `/sol:go` | `$sol-go` |
| 要件と計画を作成 | `/sol:kickoff` | `$sol-kickoff` |
| 画面の見本を作成 | `/sol:design` | `$sol-design` |
| 承認済みの画面を実装 | `/sol:design-build` | `$sol-design-build` |
| 計画の確認・実装 | `/sol:build` | `$sol-build` |
| 進捗と検証結果を表示 | `/sol:status` | `$sol-status` |
| 途中の計画を再開 | `/sol:resume` | `$sol-resume` |
| 停止したタスクを再試行 | `/sol:retry` | `$sol-retry` |
| 設計を整理 | `/sol:architect` | `$sol-architect` |
| 複数の案を比較 | `/sol:arena` | `$sol-arena` |
| 独立した調査を分担 | `/sol:swarm` | `$sol-swarm` |
| 差分をレビュー | `/sol:interrogate` | `$sol-interrogate` |
| 動作確認スキルを作成 | `/sol:verify-setup` | `$sol-verify-setup` |
| 失敗するテストから修正 | `/sol:tdd` | `$sol-tdd` |
| 文章を推敲 | `/sol:unslop` | `$sol-unslop` |
| コメントを整理 | `/sol:no-comments` | `$sol-no-comments` |
| 教訓を抽出 | `/sol:reflect` | `$sol-reflect` |
<!-- /catalog -->

## 開発

skills/ が共通の原本です。実行環境の差は skills/go/claude.md と scripts/codex.md に集約し、Codex 配布物は python3 scripts/package.py で生成します。dist は直接編集しません。スキル追加時は scripts/catalog.py の用途と例も追加します。

```sh
python3 scripts/catalog.py
python3 scripts/check.py
python3 -m unittest discover -s tests -v
python3 scripts/package.py
```

リリース時は .claude-plugin/plugin.json の version と CHANGELOG.md を更新します。CI は両 OS で検証し、Codex 配布物を保存します。ダッシュボードは別途用意し、server.js のある絶対パスを ~/.config/sol/dashboard-dir に記入します。
