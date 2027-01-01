#!/usr/bin/env bash
# Runs every test of this repository. With --online it also checks the sources that
# `sources.py fetch` got, and the pins, against what is published.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

uv run --no-project python scripts/tests/sources_test.py
uv run --no-project python scripts/tests/build_test.py
bash scripts/tests/release.test.sh
if [[ "${1:-}" == --online ]]; then
    uv run --no-project python scripts/sources.py verify
    uv run --no-project python scripts/sources.py evidence
fi
