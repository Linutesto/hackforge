#!/usr/bin/env bash
# hackforge → PyPI in one command. Needs PYPI_TOKEN env (recommended) or ~/.pypirc.
# Usage: PYPI_TOKEN=pypi-... ./tools/publish.sh
set -euo pipefail
cd "$(dirname "$0")/.."

if [[ -n "${PYPI_TOKEN:-}" ]]; then
  :
elif [[ -f "$HOME/.pypirc" ]]; then
  echo "note: no PYPI_TOKEN — using ~/.pypirc"
else
  echo "error: set PYPI_TOKEN=pypi-... (PyPI → Account settings → API tokens)" >&2
  exit 1
fi

rm -rf dist/
python3 -m build
if [[ -n "${PYPI_TOKEN:-}" ]]; then
  TWINE_USERNAME=__token__ TWINE_PASSWORD="$PYPI_TOKEN" python3 -m twine upload dist/*
else
  python3 -m twine upload dist/*
fi

cat <<'EOF'

Published. Next steps:
  1. ~/.local/bin/mcp-publisher publish   (server.json validated; needs `mcp-publisher login github` first if the device code lapsed)
  2. Verify at https://registry.modelcontextprotocol.io (io.github.Linutesto/hackforge)
EOF