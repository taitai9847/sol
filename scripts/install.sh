#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
case "${1:-}:${2:-install}" in
 codex:install|codex:update) python3 scripts/package.py install ;;
 codex:remove) python3 scripts/package.py remove ;;
 claude:install) claude plugin marketplace add "$PWD" && claude plugin install sol@sol-local ;;
 claude:update) claude plugin marketplace update sol-local && claude plugin update sol@sol-local ;;
 claude:remove) claude plugin uninstall sol@sol-local ;;
 *) echo 'sh scripts/install.sh codex|claude [install|update|remove]' >&2; exit 2 ;;
esac
