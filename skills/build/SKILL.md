---
name: build
description: /sol:build で PLAN.md を依存順に実装・検証し、中断時は再開する。--dry-run は読み取り専用。
disable-model-invocation: true
---

最初にスキルの実体から見た `../go/runtime.md` を読む。

# build

対象プロジェクトの Git ルートで実行する。以下の S は python3 とこのスキルの state.py の絶対パスを指す。シェルではパスを引用する。状態は親だけが S 経由で更新する。エラーを無視しない。具体的な状態形式は state.schema.json と state-template.json。

## 開始
1. 既定は PLAN.md、明示された場合はその相対パス。再開・再試行は状態に記録された計画を使う。計画がなければ /sol:kickoff を案内。S dry-run --plan パス で依存と状態を確認する。各完了条件が具体的で実行できるかを読み、プレースホルダーや不明点を報告する。--dry-run 指定時はここで依存順、対象範囲、予定コマンド、障害を返して終了。変更・起動・テスト・コミットをしない。
2. ../go/dashboard.md に従う。S status と git status --short を確認。進行中以外の無関係な変更があれば止まる。計画、DECISIONS.md、.gitignore の既存差分も利用者の作業を混ぜない。S begin --plan パス の出力を今回限りのセッションIDとして保持する。既存のセッションに相乗りしない。以後、変更コマンドには毎回 --session ID を渡す。終了・一時停止・例外時は全担当の停止確認後に S end --session ID。強制中断の場合は /sol:resume。
3. 未追跡の .sol/ が除外されるよう .gitignore を整備し、合意済みの計画・判断と今回の変更だけをコミット。状態はコミットしない。指定範囲内の依存が完了したタスクを選ぶ。既存の in_progress を最優先する。blocked は明示依頼時だけ S retry T番号。変更されたタスクと依存先は旧証拠を確認してから再評価する。自動で完了扱いしない。

## 実装
- DESIGN.md があれば対象部品・画面の承認を確認。未承認なら S block T番号 --reason 理由 とし /sol:design を案内。
- 新規依頼の直前に S start T番号（並列は --parallel 追加）を1回だけ実行。再開時は start を重ねず baseCommit からの差分、作業ツリー、テスト結果を確認し、既存の試行を判定する。未着手のまま中断した試行は同じ記録で続行。
- 新しい実装担当への最初の指示は「何よりも先に <go>/worker.md を読んでください。」。<go> は runtime.md のある絶対パス。目的、計画の節、許可範囲、完了条件を渡す。.sol/ と計画の編集は禁止。UI があれば ../design-build/SKILL.md に従わせる。
- 親が差分をレビューし完了条件を再実行。合格なら対象だけ小さくコミット（Conventional Commits）、現在の HEAD が当該実装であることを確認し S done T番号 --proof 'コマンド' '結果'（複数指定可）。変更不要で既存実装が条件を満たす場合は S done T番号 --verified-existing --proof 'コマンド' '結果'。
- 不合格なら S fail T番号 --reason 理由。todo に戻ったら前回の失敗を渡して再度 start。3回目は blocked で停止。未コミットの作業はそのまま保全し、場所と再開方法を伝える。3件ごとに成功条件と照合する。

## 並列と復旧
独立し変更範囲が重ならず作業ツリーがきれいな場合のみ並列可。start --parallel 後、記録したパスとブランチで git worktree add .sol/worktrees/T番号 -b sol/T番号 HEAD。既存なら S recover で実体と照合し一致したものだけ再利用。欠損時は git worktree list、git branch、git log で確認し、同じブランチが残っていれば git worktree add パス ブランチ で再接続。既に統合済みなら再マージしない。不一致や未確認の変更があれば停止。強制削除禁止。
担当は自分の作業ツリーだけでコミットする。親は各ツリーで検証し、全員の停止後、合格したブランチを1件ずつ git merge --no-ff し再検証。合格ならクリーンな worktree を git worktree remove し、統合済みブランチを git branch -d で片付けてから done。競合は今回の merge だけ abort、統合後に失敗したら今回のマージだけ git revert -m 1 で戻す。作業とブランチを保全し block に理由を記録。再試行時は既存ブランチの差分と取り消し履歴を比較し、必要な変更を新しいコミットとして適用して再検証する。

## 終了
S status と ../go/report.md に従い報告。DECISIONS.md に判断を記録し変更分だけコミット。PR 作成の依頼時は ../go/playbooks/opening-a-pr.md に従い、最終マージはしない。デプロイ、削除、共有ブランチへの強制 push、外部連絡は事前確認。
