#!/usr/bin/env bash
# Install a local pinned virtual environment and reproduce all figures and tables from data/.
# Plain mode without .venv (requires numpy and matplotlib):
#   bash reproduce.sh --no-venv
#   or: python3 -m reproduction
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

PYTHON="${PYTHON:-python3}"
export MPLBACKEND=Agg
export MPLCONFIGDIR="$PWD/.cache/matplotlib"
export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2

if [[ "${1:-}" == "--no-venv" ]]; then
    shift
    exec "$PYTHON" -m reproduction "$@"
fi

"$PYTHON" -c 'import sys; assert (3, 11) <= sys.version_info[:2] <= (3, 14), "Use Python 3.11 to 3.14 (or pass --no-venv)"'
if [[ ! -x .venv/bin/python ]]; then
    "$PYTHON" -m venv .venv
fi
.venv/bin/python -m pip install --disable-pip-version-check --only-binary=:all: -r requirements.lock
.venv/bin/python -m reproduction "$@"
