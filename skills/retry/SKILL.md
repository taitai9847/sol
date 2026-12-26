---
name: retry
description: /sol:retry で指定した停止タスクだけ再試行する。
disable-model-invocation: true
---

最初にスキルの実体から見た `../go/runtime.md` を読む。以下の相対パスはスキルの実体を基準に絶対パスに直し、対象プロジェクトのルートで実行。

T番号が必須。python3 ../build/state.py status で blocked と原因を確認。残った変更が対象に限られることを確かめ、../build/SKILL.md の記録済み計画で begin 後に retry T番号 --session ID を実行し、当該タスクだけ実装・検証。依存未完了なら解除せず報告。
