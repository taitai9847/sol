import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAN = """| T1 | なし | a |
| T2 | T1 | b |
### T1: A
- 完了条件: test -f a
### T2: B
- 完了条件: test -f b
"""


class Scenario(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.plan = self.root / 'PLAN.md'
        self.plan.write_text(PLAN)
        self.state = self.root / '.sol/state.json'
        self.call('git', 'init', '-q')
        self.commit()

    def commit(self):
        self.call('git', '-c', 'user.name=Test', '-c', 'user.email=test@example.org',
                  '-c', 'commit.gpgsign=false', 'commit', '--allow-empty', '-qm', 'test')

    def call(self, *cmd, ok=True):
        p = subprocess.run(cmd, cwd=self.root, env=dict(os.environ, HOME=str(self.root)),
                           text=True, capture_output=True)
        self.assertEqual(ok, p.returncode == 0, (cmd, p.stdout, p.stderr))
        return p.stdout.strip()

    def ledger(self, *args, **kw):
        return self.call(sys.executable, ROOT / 'skills/build/state.py', *args, **kw)

    def test_preview_and_cycle(self):
        self.assertIn('T1 T2', self.ledger('dry-run'))
        self.assertFalse(self.state.parent.exists())
        for value in ('T2', 'T9'):
            self.plan.write_text(PLAN.replace('なし', value))
            self.ledger('begin', ok=False)

    def test_session_and_recovery(self):
        token = self.ledger('begin')
        self.ledger('begin', ok=False)
        self.ledger('end', '--session', 'wrong', ok=False)
        self.ledger('start', 'T1', '--parallel', '--session', token)
        self.assertIn('sol/T1', self.ledger('recover'))
        self.ledger('unlock', '--confirm')
        self.ledger('begin')
        self.assertIn('1/3', self.ledger('status'))
        self.ledger('unlock', '--confirm')
        self.state.write_text('{')
        self.ledger('status', ok=False)
        self.ledger('restore', '--confirm')
        self.assertIn('in_progress', self.ledger('status'))

    def test_retries(self):
        auth = ['--session', self.ledger('begin')]
        for n in range(3):
            self.ledger('start', 'T1', *auth)
            self.ledger('fail', 'T1', '--reason', 'test', *auth)
            self.assertIn(str(n + 1) + '/3', self.ledger('status'))
        self.ledger('start', 'T1', *auth, ok=False)
        self.assertIn('blocked', self.ledger('status'))
        self.ledger('retry', 'T1', *auth)
        self.assertIn('T1 todo 0/3', self.ledger('status'))

    def test_dependencies(self):
        auth = ['--session', self.ledger('begin')]
        self.ledger('start', 'T2', *auth, ok=False)
        for key in ['T1', 'T2']:
            self.ledger('start', key, *auth)
            self.commit()
            self.ledger('done', key, *auth, ok=False)
            self.ledger('done', key, '--proof', 'git status', 'ok', *auth)
        self.ledger('end', *auth)
        self.plan.write_text(PLAN.replace('test -f a', 'test -s a'))
        self.assertEqual(2, self.ledger('dry-run').count('blocked'))
        self.assertEqual(2, self.ledger('status').count('done'))

    def test_install(self):
        folder = self.root / '.agents/skills'
        install = ('sh', ROOT / 'scripts/install.sh', 'codex')
        self.call(*install)
        self.call(*install, 'update')
        self.assertIn('name: sol-go', (folder / 'sol-go/SKILL.md').read_text())
        self.call(*install, 'remove')
        self.assertFalse(list(folder.iterdir()))
        (folder / 'sol-go').mkdir()
        self.call(*install, ok=False)
        self.assertFalse((folder / 'sol-go').is_symlink())

    def test_schema(self):
        self.ledger('begin')
        data = json.loads(self.state.read_text())
        data['tasks']['T1']['attempts'] = '1'
        self.state.write_text(json.dumps(data))
        self.ledger('status', ok=False)

    def test_concurrent_begin(self):
        runs = [subprocess.Popen([sys.executable, ROOT / 'skills/build/state.py', 'begin'],
                                 cwd=self.root, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                for _ in range(2)]
        for process in runs:
            process.communicate(timeout=10)
        self.assertEqual([0, 1], sorted(p.returncode for p in runs))

    def test_plan_switch(self):
        token = self.ledger('begin')
        self.ledger('block', 'T1', '--reason', 'waiting', '--session', token)
        self.ledger('end', '--session', token)
        (self.root / 'OTHER.md').write_text(PLAN)
        token = self.ledger('begin', '--plan', 'OTHER.md')
        self.assertNotIn('waiting', self.ledger('status'))
        self.ledger('end', '--session', token)
        self.ledger('begin', '--plan', 'PLAN.md')
        self.assertIn('waiting', self.ledger('status'))
