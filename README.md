# sol

「壁打ち → 計画 → 自動実装 → 検証」の流れを、少ないコードと強い検証で回すための Claude Code プラグインです。
[pstack](https://github.com/cursor/plugins/tree/main/pstack) の考え方(深く掘ってから速く動く、検証で締める、並列化は安全な単位で)に着想を得ていますが、**文章もコードも一から書いた独自のもの**で、pstack には依存しません。

## インストール(ローカル)

```bash
/plugin marketplace add /Users/taiyoishikawa/workspace/personal_development/sol
/plugin install sol@sol-local
```

その後 `/sol:setup-sol` でモデルを設定し、新しいセッションを開きます。

## ダッシュボード(任意)

進捗を画面で見る sol-dashboard を使う場合は、置き場所を 1 行で登録します。

```bash
echo /path/to/sol-dashboard > ~/.claude/sol-dashboard-dir
```

登録すると、`go`、`kickoff`、`design`、`build` の最初に、サーバーが動いていなければ立ち上げるかを聞きます。登録しなければ、何も聞きません。

## アプリを 0 から作るとき

```
/sol:kickoff 家族で使う TODO アプリを作りたい。スマホで、オフラインでも動く。
   → 壁打ち、試作、技術構成の比較、PLAN.md と DECISIONS.md の作成。ここで止まる。
(PLAN.md の完了条件と依存を人が確認する)
/sol:design      ← 画面のあるアプリの場合
   → Storybook にデザインシステムと画面モックを作る。方向性とモックは人が承認する。
/sol:build
   → 依存順に 1 タスクずつ実装・検証・記録。進捗は .sol/state.json に残り、
     中断しても /sol:build で再開できる。同じタスクで 3 回失敗したら止まる。マージはしない。
```

## 普段の作業

```
/sol:go スクロールが 750ms ごとにずれる。再現して、直して、検証して。
```

`go` が、依頼に合うプレイブックを選んで進めます。迷ったら `/sol:help`。

## 構成

| 種類 | 名前 | 役割 |
|---|---|---|
| 入口 | `go` | プレイブックを選び、他のスキルと委譲を束ねる |
| 計画 | `kickoff` / `build` | 壁打ちして PLAN.md を作る / PLAN.md を自動で実装する |
| デザイン | `design` / `design-build` | Storybook のモックを作る / モックをもとに実装する |
| 設計 | `architect` / `arena` | 形を先に決める / 複数案を競わせる |
| 並列・レビュー | `swarm` / `interrogate` | 並列の分担 / 再現できた指摘だけを残す |
| 理解 | `how` / `why` | 仕組み / 経緯(記録から) |
| 検証 | `tdd` / `verify-setup` | 失敗するテストを先に書く / プロジェクト用の検証スキルを生成する |
| 文章・整理 | `unslop` / `no-comments` | 文章の癖取り / コメント整理 |
| 運用 | `setup-sol` / `reflect` / `help` | モデル設定 / 教訓の反映 / 案内 |
| エージェント | `sol-worker` / `comment-reaper` | 委譲先の実行役 / コメントの査読役 |

`skills/go/playbooks/` に 9 本のプレイブック、`skills/go/principles.md` に 21 の原則があります。

## 設計の方針

- 手動で呼ぶもの(`go`、`kickoff`、`build`、`design`、`setup-sol`、`help`)には `disable-model-invocation: true` を指定する。軽い道具(`how`、`why`、`architect` など)は、モデルが必要に応じて呼べる。
- サブエージェントは毎回新しく起動し、依頼の 1 行目で共通ルール(`go/worker.md`)を読ませる。
- 自動実装のマージは人が行う。作業を止めて人の判断を待つのは、デプロイ、データ削除、共有ブランチへの強制 push、実行の外への連絡。
