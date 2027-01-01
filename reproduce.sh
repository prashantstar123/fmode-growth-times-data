#!/usr/bin/env bash
# One command that rebuilds all figures and tables of the paper from data/ and checks them against reference/:
#
#     bash reproduce.sh
#
# Needs Python 3.11 to 3.14 on Linux or macOS and, for the first run, an internet connection (numpy and matplotlib
# are installed into the folder .venv here; nothing else on the computer is changed, no administrator rights).
# Running it again reuses .venv and works without internet.
#   Another Python:                   PYTHON=python3.12 bash reproduce.sh
#   numpy and matplotlib already installed for your Python (no .venv, no internet):   bash reproduce.sh --no-venv
# All other options (--output DIR, --verify-only) are passed on to "python -m reproduction".
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

PYTHON="${PYTHON:-python3}"
export MPLBACKEND=Agg
export MPLCONFIGDIR="$PWD/.cache/matplotlib"
export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2

# Used only if the Python module "venv" cannot install pip (Debian/Ubuntu without the package python3-venv):
# the official pip wheel of PyPI, checked by its SHA-256 below.
PIP_WHEEL_FILE="pip-26.3.1-py3-none-any.whl"
PIP_WHEEL_URL="https://files.pythonhosted.org/packages/81/58/267b69da183283de67d6f1567dca30b7725f556a5a96451a096e426097e4/$PIP_WHEEL_FILE"
PIP_WHEEL_SHA256="5a08f47025d7d2502ca1434017098ba9ad26ab253cbfde8065aa4accc0d22afb"

say() { printf 'reproduce.sh: %s\n' "$*"; }
die() { printf 'reproduce.sh: %s\n' "$*" >&2; exit 1; }

# $1 = lowest minor version of Python 3, $2 = highest (empty: no upper limit)
check_python() {
    command -v "$PYTHON" >/dev/null 2>&1 \
        || die "'$PYTHON' was not found. Install Python 3.11 to 3.14 or choose another one, for example: PYTHON=python3.12 bash reproduce.sh"
    local have major minor range
    range="3.$1 or newer"
    if [[ -n "${2:-}" ]]; then range="3.$1 to 3.$2"; fi
    have="$("$PYTHON" -c 'import sys; print("%d.%d" % sys.version_info[:2])' 2>/dev/null)" \
        || die "'$PYTHON' does not start. Choose another Python 3.11 to 3.14, for example: PYTHON=python3.12 bash reproduce.sh"
    major="${have%%.*}"
    minor="${have##*.}"
    if [[ "$major" != "3" ]] || (( minor < $1 )) || { [[ -n "${2:-}" ]] && (( minor > $2 )); }; then
        die "Python $range is needed, but '$PYTHON' is Python $have. Choose another one, for example: PYTHON=python3.12 bash reproduce.sh"
    fi
}

if [[ "${1:-}" == "--no-venv" ]]; then
    shift
    check_python 10 ""
    "$PYTHON" -c 'import numpy, matplotlib' >/dev/null 2>&1 \
        || die "numpy and matplotlib are not installed for '$PYTHON'. Install them ($PYTHON -m pip install numpy matplotlib) or run without --no-venv."
    exec "$PYTHON" -m reproduction "$@"
fi

check_python 11 14

VPY=".venv/bin/python"
PINS="$("$PYTHON" -c 'import hashlib, sys; print(hashlib.sha256(open(sys.argv[1], "rb").read()).hexdigest())' requirements.lock)"

ready() {   # .venv from an earlier run, with the packages of requirements.lock
    [[ -x "$VPY" ]] && [[ "$(cat .venv/.pins 2>/dev/null || true)" == "$PINS" ]] && "$VPY" -c 'import numpy, matplotlib' >/dev/null 2>&1
}

fetch_pip_wheel() {   # into .cache/, with Python's own urllib; the SHA-256 must match
    mkdir -p .cache
    "$PYTHON" - ".cache/$PIP_WHEEL_FILE" "$PIP_WHEEL_URL" "$PIP_WHEEL_SHA256" <<'PY'
import hashlib, sys, urllib.request
from pathlib import Path

dest, url, want = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
if dest.is_file() and hashlib.sha256(dest.read_bytes()).hexdigest() == want:
    sys.exit(0)
try:
    data = urllib.request.urlopen(url, timeout=60).read()
except Exception as exc:
    print(f"reproduce.sh: pip could not be downloaded ({exc})", file=sys.stderr)
    sys.exit(1)
if hashlib.sha256(data).hexdigest() != want:
    print("reproduce.sh: the downloaded pip file has the wrong SHA-256 and is not used", file=sys.stderr)
    sys.exit(1)
dest.write_bytes(data)
PY
}

install_packages() {
    if "$VPY" -m pip --version >/dev/null 2>&1; then
        "$VPY" -m pip install --disable-pip-version-check --only-binary=:all: -r requirements.lock || return 1
    else
        fetch_pip_wheel || return 1
        "$VPY" ".cache/$PIP_WHEEL_FILE/pip" install --disable-pip-version-check --only-binary=:all: -r requirements.lock || return 1
    fi
}

use_installed_packages() {   # no internet: numpy and matplotlib that are already installed for $PYTHON
    if "$PYTHON" -c 'import numpy, matplotlib' >/dev/null 2>&1; then
        say "the packages could not be downloaded; using numpy and matplotlib that are already installed for '$PYTHON' (as with --no-venv)"
        exec "$PYTHON" -m reproduction "$@"
    fi
    die "numpy and matplotlib could not be installed (no internet connection?). Connect to the internet and run this command again, or install them yourself ($PYTHON -m pip install numpy matplotlib) and run: bash reproduce.sh --no-venv"
}

if ! ready; then
    mkdir -p .cache
    # A .venv without a working interpreter (broken earlier try) is removed; a working one is kept and completed.
    if [[ -e .venv ]] && ! "$VPY" -c 'import sys' >/dev/null 2>&1; then
        rm -rf .venv
    fi
    if [[ ! -d .venv ]]; then
        if ! "$PYTHON" -m venv .venv >.cache/venv_error.txt 2>&1; then   # Debian/Ubuntu print their message to stdout
            rm -rf .venv   # only the half-made .venv of this try
            if grep -q ensurepip .cache/venv_error.txt; then
                say "the Python module ensurepip is missing (on Debian/Ubuntu: python3-venv); creating the environment without it, no administrator rights needed"
            else
                say "the normal virtual environment could not be created; trying without pip"
            fi
            "$PYTHON" -m venv --without-pip .venv >>.cache/venv_error.txt 2>&1 \
                || die "the folder .venv could not be created with $PYTHON -m venv: $(tail -n 2 .cache/venv_error.txt)"
        fi
    fi
    install_packages || use_installed_packages "$@"
    printf '%s\n' "$PINS" > .venv/.pins
fi
exec "$VPY" -m reproduction "$@"
