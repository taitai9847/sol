"""Offline consistency checks. Run from any directory."""
import json
import re
import subprocess
import tempfile
from pathlib import Path
from catalog import render
from package import ROOT, package


def check(base, prefix):
    names = {p.name for p in base.iterdir() if p.is_dir()}
    go = base / (prefix + 'go')
    for name in names:
        folder = base / name
        source = (folder / 'SKILL.md').read_text()
        start, meta, body = source.split('---', 2)
        assert not start and re.fullmatch('[a-z][a-z0-9-]*', name), name
        assert re.findall('^name: (.+)$', meta, re.M) == [name], name
        assert len(re.findall('^description: \\S.*$', meta, re.M)) == 1 and body.strip(), name
        assert f'../{prefix}go/runtime.md' in body, name
        if prefix:
            manual = 'disable-model-invocation: true' in (ROOT / 'skills' / name[4:] / 'SKILL.md').read_text()
            assert manual == (folder / 'agents/openai.yaml').exists(), name
    for path in base.rglob('*.md'):
        text = path.read_text()
        if prefix:
            assert not re.search(r'/sol:|\.claude|AskUserQuestion|TodoWrite|disable-model-invocation', text), path
        for ref in re.findall(r'(?:/sol:|\$sol-)([a-z][a-z0-9-]*)', text):
            assert prefix + ref in names, (path, ref)
        for ref in re.findall(r'\.\./[a-z-]+/[a-z0-9./-]+\.(?:md|py|sh)', text):
            assert (path.parent / ref).is_file(), (path, ref)
        for ref in re.findall(r'<go>/([a-z0-9./-]+\.md)', text):
            assert (go / ref).is_file(), ref
    for ref in re.findall(r'\| `([a-z-]+)`', (go / 'SKILL.md').read_text()):
        assert (go / 'playbooks' / (ref + '.md')).exists(), ref
    for item in ['worker.md', 'runtime.md', 'principles.md', 'dashboard.md', 'dashboard.sh',
                 'codex.md' if prefix else 'claude.md']:
        assert (go / item).is_file(), item
    return names


if __name__ == '__main__':
    render(check=True)
    for folder in ['.claude-plugin', 'skills']:
        for path in (ROOT / folder).rglob('*.json'):
            json.loads(path.read_text())
    for folder in ['skills', 'scripts']:
        for path in (ROOT / folder).rglob('*.sh'):
            subprocess.run(['sh', '-n', path], check=True)
    with tempfile.TemporaryDirectory() as tmp:
        dest = Path(tmp) / 'codex'
        package(dest)
        names = check(ROOT / 'skills', '')
        assert check(dest / 'skills', 'sol-') == {'sol-' + n for n in names}
        print(len(names), 'skills OK × 2')
