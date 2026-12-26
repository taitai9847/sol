---
name: status
description: /sol:status で計画の進捗・失敗と証拠を表示する。
disable-model-invocation: true
---

最初にスキルの実体から見た `../go/runtime.md` を読む。以下の相対パスはスキルの実体を基準に絶対パスに直し、対象プロジェクトのルートで実行。

python3 ../build/state.py status を実行し、完了数、進行中、停止理由、証拠と再開方法を返す。未開始なら /sol:kickoff または /sol:build --dry-run を案内。変更しない。
