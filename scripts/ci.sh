#!/usr/bin/env bash
# Local equivalent of CI checks. Usage: bash scripts/ci.sh
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

MKDOCS_BIN="${MKDOCS_BIN:-mkdocs}"
PYTHON_BIN="${PYTHON_BIN:-python3}"
SITE_DIR="${SITE_DIR:-/tmp/opencode/recoil-docs-site}"

echo "==> Validate inventory"
"$PYTHON_BIN" scripts/validate_inventory.py

echo "==> Check generated docs are up to date"
"$PYTHON_BIN" scripts/generate_docs.py >/tmp/opencode/generate_docs.log
"$PYTHON_BIN" scripts/generate_projects_docs.py >/tmp/opencode/generate_projects_docs.log
"$PYTHON_BIN" scripts/update_nav.py >/tmp/opencode/update_nav.log
"$PYTHON_BIN" scripts/check_examples.py
"$PYTHON_BIN" scripts/generate_coverage.py >/dev/null
if command -v git >/dev/null 2>&1 && git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  if ! git diff --quiet -- docs inventory COVERAGE.md mkdocs.yml; then
    echo "ERROR: generated files are out of date. Commit regenerated files:" >&2
    git diff --stat -- docs inventory COVERAGE.md mkdocs.yml >&2 || true
    exit 1
  fi
fi

echo "==> Check docs links/anchors/nav"
"$PYTHON_BIN" scripts/check_docs.py

echo "==> Unit tests"
"$PYTHON_BIN" -m unittest discover -s tests -v

echo "==> Build site (strict)"
"$MKDOCS_BIN" build --strict --site-dir "$SITE_DIR"
echo "==> All checks passed"
