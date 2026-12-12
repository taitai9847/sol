---
name: setup-sol
description: sol が役割ごとに使うモデルと推論の強さを設定し、~/.claude/rules/sol-models.md に書く。初回や、モデルの選択を変えたいときに /sol:setup-sol で使う。
disable-model-invocation: true
---

# setup-sol(モデル設定)

`~/.claude/rules/sol-models.md` を書きます。Claude Code は、このフォルダの `.md` を、新しいセッションごとに読み込みます。

## 手順

1. **使えるモデルを調べる。** `Agent` ツールの `model` に渡せる値(`opus`、`sonnet`、`haiku`、`fable` など)を、確かめる。確認できない値は書かない。
2. **現状を読む。** `~/.claude/rules/sol-models.md` があれば読み、現在の選択を既定にする。なければ、下の既定を使う。
3. **予算を聞く。** `AskUserQuestion` で、次の 3 つから選ばせる(現在の選択を示す)。
   - `大`: 既定のまま(実装と判断は `high`)
   - `中`: 各役割の effort を 1 段階下げる
   - `小`: 各役割の effort を 2 段階下げる(`low` が下限)
   effort の段階は `xhigh` > `high` > `medium` > `low`。
4. **役割を見せて、確認する。** 全ての役割と選択を表にし、そのまま使うか、変えるかを聞く。
5. **書く。** ファイル全体を上書きする(再実行しても同じ結果になる)。形は次のとおり。

```
# sol のモデル設定。1 行 1 役割。行を消すと、スキルの既定に戻る。
# 予算: 大
implement: opus high
judgment: opus high
mechanical: sonnet medium
panel: opus high, sonnet high, fable high
```

6. 書いたら、新しいセッションから有効になることを伝える。
7. **任意:** プロジェクトに検証の手段がなければ、`/sol:verify-setup` を、1 回だけ勧める。
