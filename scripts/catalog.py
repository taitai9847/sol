"""Update generated skill tables in the three entry points."""
import html
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = {
    'help': ('使い方を相談', 'どのコマンドで変更の影響を調べられる？'),
    'doctor': ('環境診断', ''),
    'setup-sol': ('役割別のモデル設定', ''),
    'how': ('仕組みを調査', '一覧を読み込む順序をファイル名付きで説明して。変更不要。'),
    'why': ('履歴から理由を調査', '保存先が変わった経緯をコミットから調べて。'),
    'go': ('日常の開発', '空白だけの品名が登録できる。再現し、直して検証して。'),
    'kickoff': ('要件と計画を作成', '家族で共有できる買い物リストを作りたい。'),
    'design': ('画面の見本を作成', 'スマホ用の品物一覧を先に見たい。'),
    'design-build': ('承認済みの画面を実装', '一覧画面に実データをつないで。'),
    'build': ('計画の確認・実装', '--dry-run'),
    'status': ('進捗と検証結果を表示', ''),
    'resume': ('途中の計画を再開', ''),
    'retry': ('停止したタスクを再試行', 'T2'),
    'architect': ('設計を整理', '端末内保存と同期処理の境界を提案して。'),
    'arena': ('複数の案を比較', '重複登録を防ぐ方法を3案試して比較して。'),
    'swarm': ('独立した調査を分担', '表示と保存を別々に点検して。編集不要。'),
    'interrogate': ('差分をレビュー', '今の差分で再現できる不具合を報告して。'),
    'verify-setup': ('動作確認スキルを作成', '品物登録の確認手順を作って。'),
    'tdd': ('失敗するテストから修正', '空白だけの品名を拒否するよう直して。'),
    'unslop': ('文章を推敲', 'README の導入手順を短くして。'),
    'no-comments': ('コメントを整理', '今回の差分の冗長なコメントを整理して。'),
    'reflect': ('教訓を抽出', '今回の手戻りを減らす改善案を出して。'),
}


def render(check=False):
    assert set(EXAMPLES) == {p.parent.name for p in (ROOT / 'skills').glob('*/SKILL.md')}
    for file in ['README.md', 'skills/help/SKILL.md', 'docs/guide.html']:
        path = ROOT / file
        source = path.read_text()
        before, rest = source.split('<!-- catalog -->')
        _, after = rest.split('<!-- /catalog -->')
        rows = ['| 目的 | Claude Code | Codex |', '|---|---|---|']
        if file.startswith('skills'):
            rows = ['| 目的 | 呼び出し |', '|---|---|']
        if file.endswith('html'):
            rows = []
        for name, (purpose, arg) in EXAMPLES.items():
            if file.endswith('html'):
                sample = html.escape(('/sol:' + name + ' ' + arg).strip())
                rows.append(f'<dt>{purpose}</dt><dd><pre><code>{sample}</code></pre></dd>')
            else:
                row = f'| {purpose} | `/sol:{name}` |'
                rows.append(row if file.startswith('skills') else row + f' `$sol-{name}` |')
        result = before + '<!-- catalog -->\n' + '\n'.join(rows) + '\n<!-- /catalog -->' + after
        if check:
            assert source == result, 'python3 scripts/catalog.py: ' + file
        else:
            path.write_text(result)


if __name__ == '__main__':
    render('--check' in sys.argv)
