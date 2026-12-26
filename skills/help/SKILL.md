---
name: help
description: sol のどのスキルやプレイブックを使えばよいか迷ったときの案内。目的を聞き、使うものと、入力するプロンプトを返す。/sol:help で呼ぶ。
disable-model-invocation: true
---

最初にスキルの実体から見た `../go/runtime.md` を読む。

# help(案内)

1. ユーザーが何をしようとしているかを、1〜2 問で確かめる(すでに分かっていれば聞かない)。
2. 次の表から、最も合うものを選び、**そのまま打てるプロンプトの例**を 1 つ返す。

<!-- catalog -->
| 目的 | 呼び出し |
|---|---|
| 使い方を相談 | `/sol:help` |
| 環境診断 | `/sol:doctor` |
| 役割別のモデル設定 | `/sol:setup-sol` |
| 仕組みを調査 | `/sol:how` |
| 履歴から理由を調査 | `/sol:why` |
| 日常の開発 | `/sol:go` |
| 要件と計画を作成 | `/sol:kickoff` |
| 画面の見本を作成 | `/sol:design` |
| 承認済みの画面を実装 | `/sol:design-build` |
| 計画の確認・実装 | `/sol:build` |
| 進捗と検証結果を表示 | `/sol:status` |
| 途中の計画を再開 | `/sol:resume` |
| 停止したタスクを再試行 | `/sol:retry` |
| 設計を整理 | `/sol:architect` |
| 複数の案を比較 | `/sol:arena` |
| 独立した調査を分担 | `/sol:swarm` |
| 差分をレビュー | `/sol:interrogate` |
| 動作確認スキルを作成 | `/sol:verify-setup` |
| 失敗するテストから修正 | `/sol:tdd` |
| 文章を推敲 | `/sol:unslop` |
| コメントを整理 | `/sol:no-comments` |
| 教訓を抽出 | `/sol:reflect` |
<!-- /catalog -->

3. 説明は、選んだものについてだけ。他のスキルを列挙しない。
