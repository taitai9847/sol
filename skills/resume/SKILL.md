---
name: resume
description: /sol:resume で中断した計画を再開する。
disable-model-invocation: true
---

最初にスキルの実体から見た `../go/runtime.md` を読む。以下の相対パスはスキルの実体を基準に絶対パスに直し、対象プロジェクトのルートで実行。

python3 ../build/state.py recover で履歴と実体を照合。既存セッションがあれば他の実行が停止したことを利用者が確認した場合だけ unlock --confirm。状態破損ならバックアップ復元の確認を得て restore --confirm を使う。../build/SKILL.md の再開手順を記録済みの計画で実行。blocked は解除しない。
