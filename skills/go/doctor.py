"""Read-only prerequisite checks."""
import os
import shutil
import socket
import sys
from pathlib import Path

print('Python', sys.version.split()[0], 'OK' if sys.version_info >= (3, 9) else '要更新')
for name in ('git', 'claude', 'codex', 'node', 'curl'):
    print(name, shutil.which(name) or '未検出')
print('Git root', (Path.cwd() / '.git').exists())
for name in ('PLAN.md', 'DESIGN.md', '.sol/state.json', '.sol/session'):
    print(name, Path(name).exists())
config = os.getenv('SOL_DASHBOARD_DIR')
for file in ('.config/sol/dashboard-dir', '.claude/sol-dashboard-dir'):
    path = Path.home() / file
    if not config and path.is_file():
        config = (path.read_text().splitlines() or [''])[0]
        break
print('dashboard', ('OK' if (Path(config) / 'server.js').is_file() else 'server.js 不明') if config else '未登録（任意）')
try:
    port = int(os.getenv('SOL_DASHBOARD_PORT') or '4321')
    if not 1 <= port <= 65535:
        raise ValueError
    with socket.create_connection(('127.0.0.1', port), timeout=1):
        print(port, '使用中。dashboard.sh check で識別')
except ConnectionRefusedError:
    print(port, '待受なし')
except (ValueError, OSError) as e:
    print('ポート設定または接続を確認', str(e))
