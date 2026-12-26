"""Local build ledger. Never executes commands from a plan."""
import argparse
import copy
import fcntl
import hashlib
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
DIR = Path('.sol')
STATE = DIR / 'state.json'
OWNER = DIR / 'session'
TEMPLATE = json.loads((HERE / 'state-template.json').read_text())
EMPTY = TEMPLATE['tasks']['T1']


def require(test, reason):
    if not test:
        raise ValueError(reason)


def git(*args):
    return subprocess.check_output(['git', *args], text=True).strip()


def now():
    return datetime.now(timezone.utc).isoformat()


def atomic(path, data):
    with tempfile.NamedTemporaryFile(dir=DIR, delete=False) as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    os.replace(f.name, path)


def validate(value, schema=None):
    if schema is None:
        schema = json.loads((HERE / 'state.schema.json').read_text())
    types = {dict: 'object', list: 'array', int: 'integer', str: 'string', type(None): 'null'}
    allowed = schema['type']
    require(types.get(type(value)) in ([allowed] if isinstance(allowed, str) else allowed), '状態の型が不正')
    if 'enum' in schema:
        require(value in schema['enum'], '状態の値が不正')
    if isinstance(value, int):
        require(value >= schema.get('minimum', 0), '負数')
    if isinstance(value, dict):
        require(set(schema.get('required', [])) <= value.keys(), '状態の項目が不足')
        for key, item in value.items():
            rule = schema.get('properties', {}).get(key, schema.get('additionalProperties'))
            require(rule and re.fullmatch(schema.get('propertyNames', {}).get('pattern', '.+'), key), key)
            validate(item, rule)
    if isinstance(value, list):
        for item in value:
            validate(item, schema['items'])


def plan(path):
    text = path.read_text()
    rows = {}
    for line in text.splitlines():
        if re.match(r'^\s*\|\s*T\d+\s*\|', line):
            key, deps, *_ = [v.strip() for v in line.strip().strip('|').split('|')]
            require(key not in rows, '重複 ' + key)
            rows[key] = [] if deps in ('なし', '—', '-') else re.split(r'[,、，\s]+', deps)
    sections = {}
    for part in re.split(r'(?m)(?=^### T\d+[:：])', text)[1:]:
        key = re.match(r'### (T\d+)', part)[1]
        part = re.split(r'(?m)^## ', part)[0].strip()
        require(key not in sections, '重複 ' + key)
        require(re.search(r'完了条件[^\n:：]*[:：]\s*\S', part), key + ' 完了条件不足')
        sections[key] = part
    require(rows and rows.keys() == sections.keys(), '依存表と ### T番号: 見出しを確認')
    hashes = {}
    while len(hashes) < len(rows):
        ready = [k for k in rows if k not in hashes and set(rows[k]) <= hashes.keys()]
        require(ready, '循環または不明な依存 ' + str(sorted(rows.keys() - hashes.keys())))
        for k in ready:
            payload = [sections[k], [(d, hashes[d]) for d in rows[k]]]
            hashes[k] = hashlib.sha256(json.dumps(payload).encode()).hexdigest()
    return rows, hashes


def read(path):
    data = json.loads(path.read_text())
    require(isinstance(data, dict), "状態が不正")
    if data.get('version') == 1:
        data['version'] = 2
        for task in data['tasks'].values():
            task.setdefault('fingerprint', None)
    validate(data)
    return data


def save(data):
    validate(data)
    if STATE.exists():
        read(STATE)
        atomic(DIR / 'state.bak.json', STATE.read_bytes())
    data['updatedAt'] = now()
    atomic(STATE, json.dumps(data, ensure_ascii=False, indent=2).encode())


def show(data):
    print(data['plan'], data['baseBranch'], data['updatedAt'])
    for key, t in data['tasks'].items():
        print(key, t['status'], str(t['attempts']) + '/3', t['error'] or '',
              t['branch'] or '', t['worktree'] or '', t['commit'] or '')
        for ev in t['evidence']:
            print('  ', ev['command'], ev['result'])


def run(a):
    cmd, key = a.command, a.task
    if cmd == 'status':
        if OWNER.exists():
            print('セッションあり', OWNER.stat().st_mtime)
        return show(read(STATE)) if STATE.exists() else print('未開始')
    if cmd == 'recover':
        if STATE.exists():
            show(read(STATE))
        print(git('worktree', 'list', '--porcelain'), git('stash', 'list'))
        return
    if cmd == 'restore':
        require(not OWNER.exists() and a.confirm, '停止確認後 --confirm')
        source = DIR / 'state.bak.json'
        read(source)
        if STATE.exists():
            shutil.copyfile(STATE, DIR / ('state-before-' + secrets.token_hex(6) + '.json'))
        return atomic(STATE, source.read_bytes())
    if cmd == 'unlock':
        require(a.confirm, '他の実行が停止済みなら --confirm')
        return OWNER.unlink()
    if cmd == 'end':
        require(OWNER.read_text() == a.session, '別セッション')
        return OWNER.unlink()
    active = read(STATE) if STATE.exists() else None
    path = Path(a.plan or (active and active['plan']) or 'PLAN.md')
    name = str(path.resolve().relative_to(Path.cwd()))
    rows, hashes = plan(path)
    branch = git('symbolic-ref', '--short', 'HEAD')
    data = active
    if active and active['plan'] != name:
        def archive(n):
            return DIR / ('plan-' + hashlib.sha256(n.encode()).hexdigest() + '.json')
        data = read(archive(name)) if archive(name).exists() else None
    if not data:
        data = dict(version=2, plan=name, baseBranch=branch, updatedAt=None, tasks={})
    require(data['baseBranch'] in (None, branch), '作業ブランチを確認 ' + str(data['baseBranch']))
    data['baseBranch'] = branch
    tasks = data['tasks']
    for k in list(tasks.keys() - rows.keys()):
        require(tasks[k]['status'] != 'in_progress', '進行中の定義を戻す ' + k)
        if tasks[k]['status'] == 'todo':
            del tasks[k]
        else:
            tasks[k].update(status='blocked', error='計画から削除')
    for k, digest in hashes.items():
        task = tasks.setdefault(k, copy.deepcopy(EMPTY))
        if task['fingerprint'] != digest:
            require(task['status'] != 'in_progress' or not task['fingerprint'], '進行中の定義変更 ' + k)
            if task['status'] in ('done', 'blocked'):
                task.update(status='blocked', error='定義または依存変更。要再確認', updatedAt=now())
            task['fingerprint'] = digest
    if cmd == 'dry-run':
        show(data)
        print('依存順', *hashes)
        return
    if cmd == 'begin':
        if active and active['plan'] != name:
            require(not any(t['status'] == 'in_progress' or t['worktree']
                            for t in active['tasks'].values()), '前の計画を復旧してから切り替える')
        require(not OWNER.exists(), '実行中。status / recover を確認')
        if active and active['plan'] != name:
            atomic(archive(active['plan']), STATE.read_bytes())
        save(data)
        token = secrets.token_hex(12)
        atomic(OWNER, token.encode())
        print(token)
        return
    require(OWNER.read_text() == a.session, '別セッション')
    require(active and read(STATE) == data, '計画が変わりました。end → dry-run → begin')
    require(key in rows, 'タスク番号が必要')
    t = tasks[key]
    status = t['status']
    if cmd == 'retry':
        require(all(tasks[k]['status'] == 'done' for k in rows[key]), '依存未完了')
        require(status == 'blocked', 'blocked のみ')
        t.update(status='todo', attempts=0, error=None, evidence=[], commit=None, startedAt=None)
    elif cmd == 'start':
        require(status == 'todo' and t['attempts'] < 3, '着手不可')
        require(all(tasks[k]['status'] == 'done' for k in rows[key]), '依存未完了')
        if a.parallel:
            t.update(branch='sol/' + key, worktree='.sol/worktrees/' + key)
        t.update(status='in_progress', attempts=t['attempts'] + 1,
                 baseCommit=git('rev-parse', 'HEAD'), startedAt=t['startedAt'] or now())
    elif cmd in ('fail', 'block'):
        require(status == 'in_progress' or (cmd == 'block' and status == 'todo'), '対象外')
        require(a.reason, '--reason が必要')
        t.update(status='blocked' if cmd == 'block' or t['attempts'] >= 3 else 'todo', error=a.reason)
    elif cmd == 'done':
        require(status == 'in_progress' and a.proof and all(all(p) for p in a.proof), '着手と --proof が必要')
        commit = git('rev-parse', 'HEAD')
        require(a.verified_existing or commit != t['baseCommit'], '実装コミットが必要')
        t.update(status='done', commit=commit, branch=None, worktree=None, error=None,
                 evidence=[dict(command=c, result=r) for c, r in a.proof])
    t['updatedAt'] = now()
    save(data)
    print(key, t['status'])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('command', choices='begin end start done fail block retry dry-run status recover unlock restore'.split())
    parser.add_argument('task', nargs='?')
    parser.add_argument('--plan')
    parser.add_argument('--session')
    parser.add_argument('--reason')
    parser.add_argument('--proof', nargs=2, action='append')
    parser.add_argument('--verified-existing', action='store_true')
    parser.add_argument('--parallel', action='store_true')
    parser.add_argument('--confirm', action='store_true')
    a = parser.parse_args()
    require(not git('rev-parse', '--show-prefix'), 'リポジトリ直下で実行')
    require(not DIR.is_symlink(), '.sol リンク不可')
    if a.command in ('dry-run', 'status', 'recover'):
        return run(a)
    DIR.mkdir(exist_ok=True)
    with (DIR / 'lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        run(a)


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
