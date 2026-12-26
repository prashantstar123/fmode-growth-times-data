"""Integrity, numerical, table-cell, and figure-data verification against reference/."""
from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path

from .data import DATA, FIGURE_STEMS, REFERENCE, ROOT, load_l4, read_csv_rows
from .tables import TABLE_NAMES, parse_tex_cells


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_inputs() -> int:
    """Check SHA-256 of every data and reference file recorded in reference/input_manifest.json."""
    manifest_path = REFERENCE / "input_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    for rel, expected in manifest.items():
        p = ROOT / rel
        if not p.is_file():
            raise ValueError(f"Missing input/reference file: {rel}")
        actual = sha256_file(p)
        if actual != expected:
            raise ValueError(f"Checksum mismatch for {rel}: {actual} != {expected}")
    return len(manifest)


def verify_eos_and_l4() -> dict[str, object]:
    """Verify thermodynamic continuity of data/eos/*.csv and consistency of l=m=4 tables."""
    max_jump = 0.0
    for fn in ("nucleonic_rmf.csv", "hyperonic_rmf.csv", "apr4_comparison.csv"):
        rows = read_csv_rows(DATA / "eos" / fn)
        for i in range(1, len(rows)):
            r_prev, r_cur = rows[i - 1], rows[i]
            rho = float(r_cur["rho_min_g_cm3"])
            if rho != float(r_prev["rho_max_g_cm3"]):
                raise ValueError(f"EOS density join mismatch in {fn} segment {i + 1}")
            p1 = float(r_prev["K"]) * rho ** float(r_prev["Gamma"]) + float(r_prev["Lambda_g_cm3"])
            p2 = float(r_cur["K"]) * rho ** float(r_cur["Gamma"]) + float(r_cur["Lambda_g_cm3"])
            jump = abs(p2 / p1 - 1.0)
            max_jump = max(max_jump, jump)
            if jump > 1e-11:
                raise ValueError(f"EOS pressure discontinuity {jump} in {fn} segment {i + 1}")

    l4_rows, on4_rows = load_l4()
    if len(l4_rows) != 9 or len(on4_rows) != 3:
        raise ValueError(f"Unexpected l=m=4 counts: {len(l4_rows)}, {len(on4_rows)}")
    return dict(eos_max_pressure_rel_jump=max_jump, l4_models=len(l4_rows), l4_onsets=len(on4_rows))


def verify_tables(out_tables_dir: Path) -> dict[str, int]:
    """Compare every generated table file and every printed cell against reference/."""
    expected_cells = json.loads((REFERENCE / "table_cells.json").read_text(encoding="utf-8"))
    counts: dict[str, int] = {}
    for name in TABLE_NAMES:
        gen_path = out_tables_dir / f"{name}.tex"
        ref_path = REFERENCE / "tables" / f"{name}.tex"
        if not gen_path.is_file():
            raise ValueError(f"Missing generated table: {gen_path}")
        gen_text = gen_path.read_text(encoding="utf-8")
        ref_text = ref_path.read_text(encoding="utf-8")
        if gen_text != ref_text:
            raise ValueError(f"LaTeX mismatch in {name}.tex compared with reference/tables/{name}.tex")

        actual_grid = parse_tex_cells(gen_text)
        golden_grid = expected_cells[name]
        if len(actual_grid) != len(golden_grid):
            raise ValueError(f"Row count mismatch in {name}: {len(actual_grid)} != {len(golden_grid)}")
        n_cells = 0
        for i, (arow, erow) in enumerate(zip(actual_grid, golden_grid)):
            if len(arow) != len(erow):
                raise ValueError(f"Column count mismatch in {name} row {i}: {len(arow)} != {len(erow)}")
            for j, (a, e) in enumerate(zip(arow, erow)):
                if a != e:
                    raise ValueError(f"Cell mismatch in {name}[{i},{j}]: {a!r} != {e!r}")
                n_cells += 1
        counts[name] = n_cells
    return counts


def _compare_csv_numeric(gen_path: Path, ref_path: Path, rtol: float = 1e-11, atol: float = 1e-14) -> int:
    with gen_path.open("r", encoding="utf-8", newline="") as fg, ref_path.open("r", encoding="utf-8", newline="") as fr:
        rg = list(csv.reader(fg))
        rr = list(csv.reader(fr))
    if len(rg) != len(rr):
        raise ValueError(f"Row count mismatch in {gen_path.name}: {len(rg)} != {len(rr)}")
    if rg[0] != rr[0]:
        raise ValueError(f"Header mismatch in {gen_path.name}: {rg[0]} != {rr[0]}")
    for row_idx, (ag, ar) in enumerate(zip(rg[1:], rr[1:]), start=1):
        if len(ag) != len(ar):
            raise ValueError(f"Column count mismatch in {gen_path.name} row {row_idx}")
        for col_idx, (vg, vr) in enumerate(zip(ag, ar)):
            if vg == vr:
                continue
            try:
                fg_v, fr_v = float(vg), float(vr)
            except ValueError as exc:
                raise ValueError(
                    f"String mismatch in {gen_path.name}[{row_idx},{col_idx}]: {vg!r} != {vr!r}"
                ) from exc
            if not math.isclose(fg_v, fr_v, rel_tol=rtol, abs_tol=atol):
                raise ValueError(
                    f"Numeric mismatch in {gen_path.name}[{row_idx},{col_idx}]: {fg_v} != {fr_v}"
                )
    return len(rg) - 1


def verify_figures(out_figures_dir: Path) -> dict[str, object]:
    """Check every generated PDF and compare every plotted-data CSV with reference/figure_data/."""
    pdf_hashes: dict[str, str] = {}
    csv_rows: dict[str, int] = {}
    for stem in FIGURE_STEMS:
        pdf_path = out_figures_dir / f"{stem}.pdf"
        if not pdf_path.is_file():
            raise ValueError(f"Missing figure PDF: {pdf_path.name}")
        head = pdf_path.read_bytes()[:5]
        if head != b"%PDF-" or pdf_path.stat().st_size < 10000:
            raise ValueError(f"Malformed or unexpectedly small figure PDF: {pdf_path.name}")
        pdf_hashes[pdf_path.name] = sha256_file(pdf_path)

        gen_csv = out_figures_dir / f"{stem}_data.csv"
        ref_csv = REFERENCE / "figure_data" / f"{stem}_data.csv"
        if not gen_csv.is_file():
            raise ValueError(f"Missing figure data CSV: {gen_csv.name}")
        csv_rows[gen_csv.name] = _compare_csv_numeric(gen_csv, ref_csv)
    return dict(pdf_hashes=pdf_hashes, plotted_data_rows=csv_rows)
