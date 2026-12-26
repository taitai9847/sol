---
name: doctor
description: /sol:doctor で環境と導入状況を診断する。
disable-model-invocation: true
---

最初にスキルの実体から見た `../go/runtime.md` を読む。以下の相対パスはスキルの実体を基準に絶対パスに直し、対象プロジェクトのルートで実行。

../go/doctor.py を python3 で実行し、必須の Git・Python 3.9 以上と利用中のホスト、任意のダッシュボード依存を分けて報告する。ポート使用中なら sh ../go/dashboard.sh check で識別する。インストールや変更はしない。
