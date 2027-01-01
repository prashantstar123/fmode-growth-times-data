# Damping and growth times of the f-mode of rapidly rotating neutron stars in full general relativity

[![Reproduce figures and tables](https://github.com/prashantstar123/fmode-growth-times-data/actions/workflows/reproduce.yml/badge.svg)](https://github.com/prashantstar123/fmode-growth-times-data/actions/workflows/reproduce.yml)

**Version 1.2.0** — Data and reproduction scripts for P. Thakur, *Damping and growth
times of the f-mode of rapidly rotating neutron stars in full general relativity* (2026),
[arXiv:2612.45933](https://arxiv.org/abs/2612.45933), archived on Zenodo ([10.5281/zenodo.24768687](https://doi.org/10.5281/zenodo.24768687), one record with the paper, this package and the
files of the three-dimensional simulations) and hosted at
[https://github.com/prashantstar123/fmode-growth-times-data](https://github.com/prashantstar123/fmode-growth-times-data).
The calculation code is not part of this repository.

## Changes in version 1.2.0

- The uncertainties of eleven rates in `data/table_A1.csv` (the counter-rotating $\ell=m=2$ rates from the energy
  balance, without footnote b) and of two comparison times in `data/table_comparison.csv` ($\chi = 0.55$ and $0.58$) now
  contain the largest difference between our two ways to obtain the rates in all 13 comparisons (2.0 %, before 1.3 %).
  Tables A1 and III change accordingly (eleven cells of Table A1 and the value 208(4) d of Table III). No rate and no
  frequency changed.
- `data/tests_two_ways.csv` now holds all 13 comparisons (six more rows: three nucleonic and one hyperonic star of
  $1.8\,M_\odot$ and two APR4 stars) and the new last column `abs_f_Hz`.
- New file `data/test_fixed_spacetime_grids.csv`: the smallest fixed-spacetime frequency, 27.9 Hz, on two grids and with
  three values of the artificial dissipation (Sec. IV B).
- `reproduce.sh` now also works on Ubuntu without `python3-venv` and without administrator rights, reuses `.venv` when it
  is run again, and gives one clear line for an unsuitable Python. The workflow in `.github/workflows/` runs it on
  Ubuntu (Python 3.11 to 3.14) and macOS (Python 3.12) and keeps the folder `output/` as a download.
- Reproduction, tests, reference tables, checksums and `docs/DATA_DICTIONARY.md` follow these changes. Every other
  number of the 30 CSV tables of version 1.1.0 is unchanged (checked cell by cell).

## What is new in version 1.1.0

No numerical value from version 1.0.0 was changed, and all 6 figures are unchanged (one comment
line in the headers of the three EOS segment tables in `data/eos/` was clarified; all 13 original
numerical datasets are otherwise unchanged). Version 1.1.0 extends the record to rebuild all 6
figures and all 6 tables of the updated paper and to include the verification-test datasets and
onset stars cited in the text:

- **Updated and new tables (6 tables, 918 cells):** Table II now includes the $\ell=m=4$ onset and
  growth columns and frequencies $f$ to one decimal place; Table III now includes the spin
  frequencies of the reference and of this work and writes `d` for day-scale times; Table IV
  ($T/|W|$ and fixed-spacetime vs full-GR $\ell=m=3$ instability, including fixed-spacetime
  frequencies $f$ at $\Omega/\Omega_{\rm p}=0.99$ and parenthesized second-mode entries) and
  Table A2 ($\ell=m=4$ modes of the $1.4\,M_\odot$ stars) are newly rebuilt and verified cell by
  cell.
- **Seventeen new CSV datasets in `data/`:** `onset_stars_l2.csv`, `frequency_uncertainties.csv`,
  `tests_nonrotating_one_dimensional.csv`, `fixed_spacetime_published_formulas.csv`,
  `fixed_spacetime_second_modes.csv`, `table_comparison_chi0p57.csv`,
  `onset_T_over_W_published_formula.csv`, `onset_scan_l3.csv`, `onset_scan_l4.csv`,
  `eos/apr4_adjusted_parameters.csv`, `onset_T_over_W.csv`,
  `fixed_spacetime_l3_onset_and_growth.csv`, `formula_comparison_full_GR.csv`,
  `tests_polytropes_full_GR.csv`, `tests_polytropes_fixed_spacetime.csv`, `tests_two_ways.csv`,
  and `test_far_zone.csv`.

## Summary of results

Close to the largest spin, the $\ell=m=2$ mode grows in 8.3–30 minutes in the $1.8\,M_\odot$ stars,
but in 26 days to 5.8 years in the $1.4\,M_\odot$ stars. In all stars, the $\ell=m=3$ mode
becomes unstable at a lower spin; close to the largest spin it grows about 30 to 600 times faster
in the $1.4\,M_\odot$ stars, but 3 to 4 times more slowly in the $1.8\,M_\odot$ stars. In the
$1.4\,M_\odot$ stars, the $\ell=m=4$ mode becomes unstable at a still lower spin, but grows 6 to 7
times more slowly than the $\ell=m=3$ mode close to the largest spin. With a fixed spacetime, the
$\ell=m=2$ mode would remain stable in all models.

## One command

On Linux or macOS with Python 3.11 to 3.14 (nothing else is needed), run from the repository root:

```bash
bash reproduce.sh
```

This creates a local `.venv`, installs the 11 pinned binary wheels in `requirements.lock`
(`numpy` and `matplotlib` only; no `scipy`, LaTeX, or GPU required), verifies all 44 SHA-256
checksums in `reference/input_manifest.json`, rebuilds all 6 figures and all 6 tables into
`output/`, compares exported figure data with reference CSVs (and checks PDF headers and sizes),
and verifies all 918 table cells against `reference/`.
After installation, a full run takes a few seconds and ends with a line starting `PASS`. The first run needs an
internet connection for `numpy` and `matplotlib` and no administrator rights. If the Python module `venv` is
incomplete (Ubuntu without `python3-venv`), the script works without it. Running the command again, also after
an interrupted first try, reuses `.venv`; it then works offline, too. With an unsuitable Python, the script says
so in one line; choose another one with `PYTHON=python3.12 bash reproduce.sh`.

If you already have Python ($\ge 3.10$) with `numpy` and `matplotlib` installed, skip `.venv` and
run `python3 -m reproduction` (or `bash reproduce.sh --no-venv`). The script does the same by itself, with a
one-line message, if `numpy` and `matplotlib` cannot be downloaded but are installed.

On Windows, run `python -m pip install numpy matplotlib` and then `python -m reproduction` (the scripts
contain no parts that only work on Linux or macOS; not tested on Windows).

### Extra options and troubleshooting

- **Offline / custom output:** run offline with `bash reproduce.sh --no-venv` or `python3 -m reproduction` (with existing `numpy` and `matplotlib`), or `.venv/bin/python -m reproduction` after initial `.venv` setup; pass `--output DIR` or `--verify-only`, or run `python3 -m unittest discover -s tests -v` (or `.venv/bin/python -m unittest discover -s tests -v`) for unit tests.
- **Missing `venv`:** not a problem; `bash reproduce.sh` then builds `.venv` without it. To start again from nothing, delete the folders `.venv` and `.cache`.
- **PDF bytes:** font or metadata versions can change PDF bytes across machines; numbers are checked via `output/figures/figure*_data.csv` and `output/tables/table*.tex`.
- **Checksum mismatch:** check that no file in `data/` or `reference/` has been modified.

## What comes out

All generated files go into `output/`:

- `output/figures/figure1.pdf` ... `figure5.pdf`, `figureA1.pdf`: all 6 vector PDF figures.
- `output/figures/figure1_data.csv` ... `figure5_data.csv`, `figureA1_data.csv`: exported figure data points and reference/extrapolation series (excluding the interpolated guide curves of Figures 1, 4, and 5), compared against `reference/figure_data/`.
- `output/tables/table1.tex`, `table2.tex`, `table3.tex`, `table4.tex`, `tableA1.tex`, `tableA2.tex`: LaTeX rows for Tables I, II, III, IV, A1, and A2, checked cell by cell (918 cells) against `reference/tables/` and `reference/table_cells.json`.
- `output/verification.json`: checksum count (44), verified cell and row counts, dataset consistency checks, versions, PDF hashes, and runtime.

## Where to find what the paper mentions

Every item that the paper refers to in the public data record is listed here in order of appearance:

- **Parameters of the two RMF equations of state** (Sec. II A; piecewise-polytropic parameters with a continuous speed of sound only; SLy4 uses the parameters of O'Boyle *et al.*, 2020): `data/eos/nucleonic_rmf.csv` and `data/eos/hyperonic_rmf.csv`.
- **Additional models close to $f = 0$ used to find the instability onsets** (Sec. II D; Tables I and II; cubic polynomial in axis ratio for $\ell=m=2$, quadratic in $\Omega/\Omega_{\rm p}$ for $\ell=m=3$ and $\ell=m=4$): `data/onset_stars_l2.csv` ($\ell=m=2$, 24 stars across all six sequences — 4 stars per sequence that gave the $\ell=m=2$ onsets and uncertainties; `data/onset_scan_l2.csv` is a coarser 22-model scan used only for the smooth guide curves of Figure 1), `data/onset_scan_l3.csv` ($\ell=m=3$, 18 models across all six sequences), and `data/onset_scan_l4.csv` ($\ell=m=4$, 9 models across the three $1.4\,M_\odot$ sequences).
- **Results of the independent one-dimensional calculation without rotation** (Sec. II F; full-GR $\ell=2$ and $\ell=3$ nonrotating stars beside our two-dimensional results): `data/tests_nonrotating_one_dimensional.csv`.
- **Published and our frequencies of the polytropic stars** (Secs. II F and IV B): `data/tests_polytropes_full_GR.csv` (12 polytropic stars `BU0`–`BUK` in full GR vs Krüger and Kokkotas, 2020) and `data/tests_polytropes_fixed_spacetime.csv` (5 polytropic stars `ZinkS0`–`ZinkS4` with a fixed spacetime vs Zink *et al.*, 2010, plus 12 nonrotating fixed-spacetime 1D checks).
- **Uncertainties of all frequencies in Tables A1 and A2** (Sec. II F; all 144 frequencies of Table A1 and all 9 frequencies of Table A2): `data/frequency_uncertainties.csv`.
- **Ratios of the rates from our two ways and far-zone power test** (Sec. II F; energy balance divided by outgoing/incoming pair of solutions for 13 rotating $\ell=m=2$ modes — seven SLy4, three nucleonic and one hyperonic star of $1.8\,M_\odot$, two APR4 stars — with $|f|=131$–$2959\,\mathrm{Hz}$ in the column `abs_f_Hz`, and far-zone wave power check): `data/tests_two_ways.csv` (with the corresponding pair-of-solutions rates in `data/table_A1.csv` and `data/table_comparison.csv`) and `data/test_far_zone.csv`. The largest of the 13 differences, 2.0 %, is part of the uncertainties of the energy-balance rates in Tables A1 and III.
- **Smallest frequency with a fixed spacetime on two grids and with three values of the dissipation** (Sec. IV B; the $\ell=m=2$ frequency of 27.9 Hz of the SLy4 star of $1.8\,M_\odot$ at $\Omega/\Omega_{\rm p}=0.99$ changes by less than 0.1 Hz; four of the six sequences): `data/test_fixed_spacetime_grids.csv`.
- **Moments of inertia of our models (used for the crosses of Fig. 2)** (Sec. III B): `data/table_A1.csv` (column `I_1e45_g_cm2`, 31 populated models, including all 18 growing $\ell=m=2$ models shown in Fig. 2; RNS moments of inertia for all 42 rotating models are also given in `data/formula_comparison_full_GR.csv`, column `I_formula_1e45_g_cm2`).
- **Quadrupole estimate for all 48 models** (Sec. III C, Fig. 3; ratios of radiated power, mode energy, and damping/growth rate to full GR): `data/quadrupole_estimate.csv`.
- **Comparison of all 42 rotating models with Krüger's (2026) universal frequency formula** (Sec. IV A): `data/formula_comparison_full_GR.csv`.
- **Three adjusted parameters of the smoothed APR4 equation of state, calibration spin at $\chi = 0.57$, and the APR4 comparison star** (Sec. IV A, Table III): `data/eos/apr4_adjusted_parameters.csv` (crust constant $K_0$, pressure parameter $\log_{10} p_1$ at the first dividing density of the core before the smoothing, and second core-piece exponent $\Gamma_2$, beside the published values of Read *et al.*, 2009), `data/eos/apr4_comparison.csv` (complete 7-segment smoothed APR4 EOS), `data/table_comparison.csv` ($M_{\rm b} = 2\,M_\odot$ comparison sequence with Gao and Shibata), and `data/table_comparison_chi0p57.csv` (calibration spin frequency at $\chi = 0.57$: reference $1165.9\,\mathrm{Hz}$, ours $1166.0\,\mathrm{Hz}$).
- **Published fixed-spacetime fitting formulas applied to all 48 models** (Sec. IV B; counter-rotating $\ell=m=2$ inertial-frame frequencies from Doneva *et al.*, 2013, and Doneva and Kokkotas, 2015, showing no onset in any of the six sequences): `data/fixed_spacetime_published_formulas.csv`.
- **Second fixed-spacetime modes of the four RMF stars at $\Omega/\Omega_{\rm p} = 0.99$** (Sec. IV B, Table IV; frequency, growth time, share of the $f$-mode character, and growth-time factor against full GR, changing the $1.8\,M_\odot$ factor by up to about 26%): `data/fixed_spacetime_second_modes.csv` (alongside the full-GR vs fixed-spacetime $\ell=m=3$ summary in `data/fixed_spacetime_l3_onset_and_growth.csv`).
- **Published onset $T/\lvert W\rvert$ formula for $\ell=m=2$ compared with our full-GR onsets** (Sec. IV C; formula of Morsink, Stergioulas, and Blattnig, 1999, giving values 14–22% below ours across all six sequences): `data/onset_T_over_W_published_formula.csv` (alongside our full-GR $T/\lvert W\rvert$ values at $\ell=m=2, 3$ onsets and $\Omega/\Omega_{\rm p} = 0.99$ for Table IV in `data/onset_T_over_W.csv`).
- **3D nonlinear simulation check** (Appendix, Fig. A1): `data/simulations_3d/FREQUENCY_TABLE.csv` and `data/simulations_3d/m2_signals_dx0.100.csv`.

## Files

| Paper item | Script | Data |
| --- | --- | --- |
| Figure 1 ($\ell=m=2$ rates vs $\Omega/\Omega_{\rm p}$) | `reproduction/figures.py` | `data/table_A1.csv`, `data/sequences.csv`, `data/onset_scan_l2.csv` (coarser scan used only for the curve) |
| Figure 2 ($\ell=m=2$ growth rate vs $\lvert f\rvert$, crosses using $I$) | `reproduction/figures.py` | `data/table_A1.csv` (column `I_1e45_g_cm2` for all 18 models) |
| Figure 3 (quadrupole estimate vs full GR) | `reproduction/figures.py` | `data/quadrupole_estimate.csv` |
| Figure 4 ($\ell=m=3$ vs $\ell=m=2$ growth rates) | `reproduction/figures.py` | `data/table_A1.csv`, `data/sequences.csv` |
| Figure 5 (full GR vs fixed spacetime) | `reproduction/figures.py` | `data/table_A1.csv`, `data/fixed_spacetime.csv` |
| Figure A1 (3D nonlinear simulation check) | `reproduction/figures.py` | `data/simulations_3d/FREQUENCY_TABLE.csv`, `data/simulations_3d/m2_signals_dx0.100.csv` |
| Table I (six sequences and $\ell=m=2$ onsets) | `reproduction/tables.py` | `data/sequences.csv` ($\ell=m=2$ onset stars in `data/onset_stars_l2.csv`) |
| Table II ($\ell=m=2,3,4$ onsets and growth at $0.99$) | `reproduction/tables.py` | `data/sequences.csv`, `data/table_A1.csv`, `data/table_l4.csv`, `data/onset_l4.csv` (onset stars in `data/onset_stars_l2.csv` and `data/onset_scan_l{3,4}.csv`) |
| Table III (APR4 comparison with Gao and Shibata) | `reproduction/tables.py` | `data/table_comparison.csv` (calibration at $\chi = 0.57$ in `data/table_comparison_chi0p57.csv`; EOS in `data/eos/apr4_comparison.csv`, adjusted parameters in `data/eos/apr4_adjusted_parameters.csv`) |
| Table IV ($T/\lvert W\rvert$ and fixed-spacetime $\ell=m=3$) | `reproduction/tables.py` | `data/sequences.csv`, `data/onset_T_over_W.csv`, `data/fixed_spacetime_l3_onset_and_growth.csv` (second RMF modes at $0.99$ in `data/fixed_spacetime_second_modes.csv`) |
| Table A1 (all 48 models, $\ell=m=2$ and $\ell=m=3$) | `reproduction/tables.py` | `data/table_A1.csv` (frequency uncertainties in `data/frequency_uncertainties.csv`) |
| Table A2 ($\ell=m=4$ modes of $1.4\,M_\odot$ stars) | `reproduction/tables.py` | `data/table_l4.csv` (frequency uncertainties in `data/frequency_uncertainties.csv`) |
| Onset stars and interpolation checks ($\ell=m=2, 3, 4$, Sec. II D) | `reproduction/verify.py` | `data/onset_stars_l2.csv`, `data/onset_scan_l3.csv`, `data/onset_scan_l4.csv` (`data/onset_scan_l2.csv` is used only for the curve of Figure 1) |
| Frequency uncertainties for Tables A1 and A2 (Sec. II F) | `reproduction/verify.py` | `data/frequency_uncertainties.csv` |
| Nonrotating 1D comparison, polytrope frequencies, two-way ratios, and far-zone test (Secs. II F, IV B) | `reproduction/verify.py` | `data/tests_nonrotating_one_dimensional.csv`, `data/tests_polytropes_full_GR.csv`, `data/tests_polytropes_fixed_spacetime.csv`, `data/tests_two_ways.csv`, `data/test_far_zone.csv`, `data/test_fixed_spacetime_grids.csv` |
| Published-formula comparisons (Krüger 2026; Doneva *et al.* 2013 & Doneva and Kokkotas 2015; Morsink, Stergioulas, and Blattnig 1999; Secs. IV A–C) | `reproduction/verify.py` | `data/formula_comparison_full_GR.csv`, `data/fixed_spacetime_published_formulas.csv`, `data/onset_T_over_W_published_formula.csv` |
| Fixed-spacetime second RMF modes at $\Omega/\Omega_{\rm p} = 0.99$ (Sec. IV B) | `reproduction/verify.py` | `data/fixed_spacetime_second_modes.csv` |
| Parameters of the two RMF EOSs and the smoothed APR4 EOS + $\chi=0.57$ calibration (Secs. II A, IV A) | `reproduction/verify.py` | `data/eos/{nucleonic_rmf,hyperonic_rmf,apr4_comparison,apr4_adjusted_parameters}.csv`, `data/table_comparison_chi0p57.csv` |

```text
reproduce.sh          one-command environment setup, generation, and verification
requirements.lock     11 pinned numpy and matplotlib wheels
reproduction/         pure-NumPy interpolation, figure/table scripts, verifier
data/                 31 CSV datasets (full-GR modes, uncertainties, onset stars/scans, fixed-spacetime, formula checks, tests, EOS tables, 3D check)
reference/            SHA-256 manifest (44 files), paper table cells (6 tables), reference figure data (6 figures)
docs/                 data dictionary (DATA_DICTIONARY.md)
tests/                automated regression tests
```

The two files in `data/simulations_3d/` are copied unchanged from the files of the three-dimensional
simulations (`fmode_3d_simulations_record.zip`), which are in the same Zenodo record and in its first
version of 3 December 2026 ([10.5281/zenodo.24768688](https://doi.org/10.5281/zenodo.24768688)).

## Units and signs

Linear perturbations vary as $\delta Q(t,r,\theta,\phi) = \mathrm{Re}[\hat Q(r,\theta)\exp(2\pi i f t + \gamma t + i m \phi)]$ with $m > 0$.
In the inertial frame, $f > 0$ travels against the stellar rotation and $f < 0$ travels with it; $\lvert f\rvert$ (Hz) is the gravitational-wave frequency.
Positive $\gamma$ ($\mathrm{s}^{-1}$) is growth and negative $\gamma$ is damping, with amplitude $e$-folding time $\tau = 1/\lvert\gamma\rvert$.
Masses ($M_\odot$) use the IAU 2015 nominal solar mass parameter ($G M_\odot = 1.3271244 \times 10^{26}\,\mathrm{cm^3\,s^{-2}}$,
$c = 2.99792458 \times 10^{10}\,\mathrm{cm\,s^{-1}}$, $G = 6.67430 \times 10^{-8}\,\mathrm{cm^3\,g^{-1}\,s^{-2}}$),
except the native RNS formula-input mass columns noted in the data dictionary;
radii are in km and moments of inertia in $10^{45}\,\mathrm{g\,cm^2}$.
See [docs/DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md) for every column, unit, and empty-cell convention across `data/` and `reference/figure_data/`.

## How to cite

If you use these data or scripts, please cite the paper:

> P. Thakur, *Damping and growth times of the f-mode of rapidly rotating neutron stars in full general relativity* (2026), [arXiv:2612.45933](https://arxiv.org/abs/2612.45933) [gr-qc].

and the Zenodo record with this dataset (version 1.2.0): [10.5281/zenodo.24768687](https://doi.org/10.5281/zenodo.24768687) (repository: [https://github.com/prashantstar123/fmode-growth-times-data](https://github.com/prashantstar123/fmode-growth-times-data)).
Machine-readable entries are in [CITATION.cff](CITATION.cff) and [CITATION.bib](CITATION.bib).

## License

The reproduction scripts are licensed under the MIT License, and the numerical data in `data/`,
reference files in `reference/`, and documentation in `docs/` and `README.md` are licensed under
CC BY 4.0. See [LICENSE](LICENSE).
