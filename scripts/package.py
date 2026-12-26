"""Build a standalone Codex plugin or register its skills locally."""
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'dist/codex'


def package(dest):
    dest.mkdir(parents=True)
    meta = json.loads((ROOT / '.claude-plugin/plugin.json').read_text())
    manifest = {k: meta[k] for k in ('name', 'version', 'description')}
    manifest['$schema'] = 'https://agent-plugins.org/schemas/1.0.0/plugin.schema.json'
    (dest / 'plugin.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2))
    for source in sorted((ROOT / 'skills').glob('*/SKILL.md')):
        name = 'sol-' + source.parent.name
        folder = dest / 'skills' / name
        shutil.copytree(source.parent, folder, ignore=shutil.ignore_patterns('claude.md', '__pycache__'))
        if name == 'sol-go':
            shutil.copy(ROOT / 'scripts/codex.md', folder)
            shutil.copytree(ROOT / 'agents', folder / 'roles')
        if 'disable-model-invocation: true' in source.read_text():
            (folder / 'agents').mkdir()
            (folder / 'agents/openai.yaml').write_text('policy:\n  allow_implicit_invocation: false\n')
        for path in folder.rglob('*.md'):
            body = path.read_text().replace('/sol:', '$sol-').replace('claude.md', 'codex.md')
            body = body.replace('../build/', '../sol-build/').replace('../design-build/', '../sol-design-build/').replace('go/', 'sol-go/').replace('`go` フォルダ', '`sol-go` フォルダ')
            body = body.replace('`go` スキル', '`sol-go` スキル').replace('`design-build` フォルダ', '`sol-design-build` フォルダ')
            if path.name == 'SKILL.md':
                body = body.replace('name: ' + source.parent.name + '\n', 'name: ' + name + '\n', 1)
                body = body.replace('disable-model-invocation: true\n', '')
            path.write_text(body)


def register(remove=False):
    home = Path.home() / '.agents/skills'
    targets = list((OUT / 'skills').glob('sol-*'))
    if remove and home.exists():
        targets += [OUT / 'skills' / p.name for p in home.glob('sol-*') if p.is_symlink()]
    for target in targets:
        link = home / target.name
        owned = link.is_symlink() and Path(os.readlink(link)) == target
        if remove:
            if owned:
                link.unlink()
        elif os.path.lexists(link) and not owned:
            raise SystemExit(f'競合。既存の登録を保持します: {link}')
    if not remove:
        home.mkdir(parents=True, exist_ok=True)
        for target in targets:
            link = home / target.name
            if not link.is_symlink():
                link.symlink_to(target, target_is_directory=True)


if __name__ == '__main__':
    action = sys.argv[1:] or ['build']
    if action == ['remove']:
        register(True)
    elif action in (['build'], ['install']):
        OUT.parent.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=OUT.parent) as tmp:
            new = Path(tmp) / 'new'
            package(new)
            if OUT.exists():
                if not (OUT / '.sol-generated').is_file():
                    sys.exit('既存の dist/codex を保護しました')
                OUT.rename(Path(tmp) / 'old')
            (new / '.sol-generated').touch()
            new.rename(OUT)
        if action == ['install']:
            register()
        print(OUT)
    else:
        sys.exit('package.py [build|install|remove]')
