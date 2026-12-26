# Damping and growth times of the f-mode of rapidly rotating neutron stars in full general relativity

Data and reproduction scripts for P. Thakur and Y. Lim, *Damping and growth times of the f-mode of
rapidly rotating neutron stars in full general relativity* (2026), archived on Zenodo
([10.5281/zenodo.25646830](https://doi.org/10.5281/zenodo.25646830)) and hosted at
[https://github.com/prashantstar123/fmode-growth-times-data](https://github.com/prashantstar123/fmode-growth-times-data).
The calculation code is not part of this repository.

## Summary of results

Close to the largest spin, the $\ell=m=2$ mode grows in 8–30 minutes in the $1.8\,M_\odot$ stars,
but in 26 days to 5.8 years in the $1.4\,M_\odot$ stars. In all stars, the $\ell=m=3$ mode
becomes unstable at a lower spin; close to the largest spin it grows about 30 to 600 times faster
in the $1.4\,M_\odot$ stars, but 3 to 4 times more slowly in the $1.8\,M_\odot$ stars. With a
fixed spacetime, the $\ell=m=2$ mode would remain stable in all models.

## One command

On Linux or macOS with Python 3.11 to 3.14 (with `venv` and `pip`), run from the repository root:

```bash
bash reproduce.sh
```

This creates a local `.venv`, installs the 11 pinned binary wheels in `requirements.lock`
(`numpy` and `matplotlib` only; no `scipy`, LaTeX, or GPU required), verifies all 24 SHA-256
checksums in `reference/input_manifest.json`, rebuilds all 6 figures and all 4 tables into
`output/`, and checks every plotted figure number and all 762 table cells against `reference/`.
After installation, a full run takes a few seconds and ends with a line starting `PASS`.

If you already have Python ($\ge 3.10$) with `numpy` and `matplotlib` installed, skip `.venv` and
run `python3 -m reproduction` (or `bash reproduce.sh --no-venv`).

### Extra options and troubleshooting

- **Offline / custom output:** after setup no network is needed; pass `--output DIR` or `--verify-only`, or run `.venv/bin/python -m unittest discover -s tests -v` for unit tests.
- **Missing `venv`:** install `python3-venv`, or run `python3 -m reproduction` with existing `numpy` and `matplotlib`.
- **PDF bytes:** font or metadata versions can change PDF bytes across machines; numbers are checked via `output/figures/figure*_data.csv` and `output/tables/table*.tex`.
- **Checksum mismatch:** check that no file in `data/` or `reference/` has been modified.

## What comes out

All generated files go into `output/`:

- `output/figures/figure1.pdf` ... `figure5.pdf`, `figureA1.pdf`: all 6 vector PDF figures.
- `output/figures/figure1_data.csv` ... `figure5_data.csv`, `figureA1_data.csv`: exact plotted numbers, checked against `reference/figure_data/`.
- `output/tables/table1.tex`, `table2.tex`, `table3.tex`, `tableA1.tex`: LaTeX rows for Tables I, II, III, and A1, checked cell by cell (762 cells) against `reference/tables/` and `reference/table_cells.json`.
- `output/verification.json`: checksum count (24), verified cell and row counts, versions, PDF hashes, and runtime.

## Files

| Paper item | Script | Data |
| --- | --- | --- |
| Figure 1 ($\ell=m=2$ rates vs $\Omega/\Omega_{\rm p}$) | `reproduction/figures.py` | `data/table_A1.csv`, `data/sequences.csv`, `data/onset_scan_l2.csv` |
| Figure 2 ($\ell=m=2$ growth rate vs $\lvert f\rvert$) | `reproduction/figures.py` | `data/table_A1.csv` |
| Figure 3 (quadrupole estimate vs full GR) | `reproduction/figures.py` | `data/quadrupole_estimate.csv` |
| Figure 4 ($\ell=m=3$ vs $\ell=m=2$ growth rates) | `reproduction/figures.py` | `data/table_A1.csv`, `data/sequences.csv` |
| Figure 5 (full GR vs fixed spacetime) | `reproduction/figures.py` | `data/table_A1.csv`, `data/fixed_spacetime.csv` |
| Figure A1 (3D nonlinear simulation check) | `reproduction/figures.py` | `data/simulations_3d/FREQUENCY_TABLE.csv`, `data/simulations_3d/m2_signals_dx0.100.csv` |
| Tables I, II, III, A1 | `reproduction/tables.py` | `data/sequences.csv`, `data/table_A1.csv`, `data/table_comparison.csv` |
| $\ell=m=4$ results ($1.4\,M_\odot$ stars) | `reproduction/verify.py` | `data/table_l4.csv`, `data/onset_l4.csv` |
| Generalized piecewise-polytropic EOS parameters | `reproduction/verify.py` | `data/eos/{nucleonic_rmf,hyperonic_rmf,apr4_comparison}.csv` |

```text
reproduce.sh          one-command environment setup, generation, and verification
requirements.lock     11 pinned numpy and matplotlib wheels
reproduction/         pure-NumPy interpolation, figure/table scripts, verifier
data/                 13 CSV datasets (full-GR modes, EOS tables, 3D check files)
reference/            SHA-256 manifest (24 files), paper table cells, reference figure data
docs/                 data dictionary (DATA_DICTIONARY.md)
tests/                automated regression tests
```

The two files in `data/simulations_3d/` are copied unchanged from the open 3D simulation record
(P. Thakur, Zenodo, [10.5281/zenodo.24768688](https://doi.org/10.5281/zenodo.24768688)).

## Units and signs

Linear perturbations vary as $\delta Q(t,r,\theta,\phi) = \mathrm{Re}[\hat Q(r,\theta)\exp(2\pi i f t + \gamma t + i m \phi)]$ with $m > 0$.
In the inertial frame, $f > 0$ travels against the stellar rotation and $f < 0$ travels with it; $\lvert f\rvert$ (Hz) is the gravitational-wave frequency.
Positive $\gamma$ ($\mathrm{s}^{-1}$) is growth and negative $\gamma$ is damping, with amplitude $e$-folding time $\tau = 1/\lvert\gamma\rvert$.
Masses ($M_\odot$) use the IAU 2015 nominal solar mass parameter ($G M_\odot = 1.3271244 \times 10^{26}\,\mathrm{cm^3\,s^{-2}}$,
$c = 2.99792458 \times 10^{10}\,\mathrm{cm\,s^{-1}}$, $G = 6.67430 \times 10^{-8}\,\mathrm{cm^3\,g^{-1}\,s^{-2}}$);
radii are in km and moments of inertia in $10^{45}\,\mathrm{g\,cm^2}$.
See [docs/DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md) for every column and unit.

## How to cite

If you use these data or scripts, please cite the paper:

> P. Thakur and Y. Lim, *Damping and growth times of the f-mode of rapidly rotating neutron stars in full general relativity* (2026).

and this dataset: [10.5281/zenodo.25646830](https://doi.org/10.5281/zenodo.25646830) (repository: [https://github.com/prashantstar123/fmode-growth-times-data](https://github.com/prashantstar123/fmode-growth-times-data)).
Machine-readable entries are in [CITATION.cff](CITATION.cff) and [CITATION.bib](CITATION.bib).

## License

The reproduction scripts are licensed under the MIT License, and the numerical data in `data/`
and documentation in `docs/` are licensed under CC BY 4.0. See [LICENSE](LICENSE).
