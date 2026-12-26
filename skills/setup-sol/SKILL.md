---
name: setup-sol
description: /sol:setup-sol で実装・判断・単純編集・レビューのモデルと推論の強さを設定する。
disable-model-invocation: true
---

最初にスキルの実体から見た `../go/runtime.md` を読む。

環境手順のモデル設定ファイルだけを対象にする。既存の設定を読み、現在使えるモデルと推論の強さを確認する。
1. 予算（小・中・大）を尋ね、利用可能な範囲で低コスト・標準・高品質の候補を提案する。上限保証ではないことを伝える。
2. implement、judgment、mechanical、panel の4行を「役割: モデル 推論の強さ」の形で見せる。panel はカンマ区切りで3人分。指定できなければ inherit。既存の選択を尊重する。
3. 確認された変更だけを保存し、保存先と新しいセッションでの確認方法を伝える。検証手段がなければ /sol:verify-setup を案内する。
