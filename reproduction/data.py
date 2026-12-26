"""Read-only loaders for the numerical data tables in data/."""
from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
REFERENCE = ROOT / "reference"

EOS_ORDER = ("SLy4", "Nucleonic RMF", "Hyperonic RMF")
MASS_ORDER = (1.8, 1.4)
SEQUENCE_ORDER = [(eos, m) for eos in EOS_ORDER for m in MASS_ORDER]
FIGURE_STEMS = ("figure1", "figure2", "figure3", "figure4", "figure5", "figureA1")


def read_csv_rows(path: Path) -> list[dict[str, str]]:
    """Read a UTF-8 CSV table, skipping leading comment lines starting with '#'."""
    with path.open("r", encoding="utf-8", newline="") as f:
        lines = [line for line in f if line.strip() and not line.lstrip().startswith("#")]
    return list(csv.DictReader(lines))


def load_sequences() -> list[dict[str, str]]:
    return read_csv_rows(DATA / "sequences.csv")


def load_table_a1() -> list[dict[str, str]]:
    return read_csv_rows(DATA / "table_A1.csv")


def load_onset_scan_l2() -> list[dict[str, str]]:
    return read_csv_rows(DATA / "onset_scan_l2.csv")


def load_quadrupole() -> list[dict[str, str]]:
    return read_csv_rows(DATA / "quadrupole_estimate.csv")


def load_fixed_spacetime() -> list[dict[str, str]]:
    return read_csv_rows(DATA / "fixed_spacetime.csv")


def load_comparison() -> list[dict[str, str]]:
    return read_csv_rows(DATA / "table_comparison.csv")


def load_l4() -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    return read_csv_rows(DATA / "table_l4.csv"), read_csv_rows(DATA / "onset_l4.csv")


def load_3d_frequency_table() -> list[dict[str, str]]:
    return read_csv_rows(DATA / "simulations_3d" / "FREQUENCY_TABLE.csv")


def load_3d_waveform() -> list[dict[str, str]]:
    return read_csv_rows(DATA / "simulations_3d" / "m2_signals_dx0.100.csv")
