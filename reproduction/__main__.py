"""One-command reproduction and verification of all figures and tables from data/."""
from __future__ import annotations

import argparse
import importlib.metadata
import json
import platform
import sys
import time
from pathlib import Path

from . import __version__, figures, tables, verify
from .data import ROOT


def _installed_packages() -> dict[str, str]:
    pkgs: dict[str, str] = {}
    lock = ROOT / "requirements.lock"
    if lock.is_file():
        for line in lock.read_text(encoding="utf-8").splitlines():
            if "==" in line:
                name = line.split("==", 1)[0].strip()
                try:
                    pkgs[name] = importlib.metadata.version(name)
                except importlib.metadata.PackageNotFoundError:
                    pass
    return pkgs


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "output")
    parser.add_argument(
        "--verify-only",
        action="store_true",
        help="Verify input checksums and existing outputs without regenerating files",
    )
    args = parser.parse_args()
    out = args.output.resolve()
    fig_dir = out / "figures"
    tab_dir = out / "tables"
    out.mkdir(parents=True, exist_ok=True)
    start = time.monotonic()

    try:
        print("Checking input and reference checksums...", flush=True)
        n_inputs = verify.verify_inputs()
        extra_checks = verify.verify_eos_and_l4()
        supp_checks = verify.verify_supplementary_datasets()

        if not args.verify_only:
            print("Generating LaTeX tables (Tables I, II, III, IV, A1, A2)...", flush=True)
            tables.generate_all(tab_dir)
            print("Rendering figures (Figures 1-5, A1)...", flush=True)
            figures.render_all(fig_dir)

        print("Comparing generated tables and plotted figure data with reference/...", flush=True)
        table_cells = verify.verify_tables(tab_dir)
        fig_checks = verify.verify_figures(fig_dir)

        total_cells = sum(table_cells.values())
        report = dict(
            status="PASS",
            package_version=__version__,
            input_files_checked=n_inputs,
            table_cells_verified=table_cells,
            total_table_cells=total_cells,
            figure_data_rows_verified=fig_checks["plotted_data_rows"],
            figure_pdf_sha256=fig_checks["pdf_hashes"],
            eos_and_l4_checks=extra_checks,
            supplementary_dataset_checks=supp_checks,
            python=platform.python_version(),
            platform=platform.system(),
            packages=_installed_packages(),
            elapsed_seconds=round(time.monotonic() - start, 3),
        )
        (out / "verification.json").write_text(
            json.dumps(report, indent=2) + "\n", encoding="utf-8"
        )
        print(
            f"PASS: 6 figures, 6 tables ({total_cells} cells), {n_inputs} checksums verified in {report['elapsed_seconds']}s.",
            flush=True,
        )
        return 0
    except Exception as exc:
        print(f"FAIL: {exc}", flush=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
