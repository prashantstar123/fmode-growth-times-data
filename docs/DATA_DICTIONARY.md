# Data dictionary

All data files in `data/` are UTF-8 comma-separated value (CSV) tables with Unix
(`LF`) line endings. The equation-of-state files in `data/eos/` begin with `#`
comment lines before the column header; all other CSV tables begin with the
column header on line 1.

## Sign conventions and physical constants

Every linear perturbation has the space-time dependence
$\delta Q(t,r,\theta,\phi) = \mathrm{Re}[\hat Q(r,\theta)\exp(2\pi i f t + \gamma t + i m \phi)]$
with azimuthal index $m > 0$:

- **Inertial-frame frequency $f$ (Hz):** $f > 0$ denotes a mode propagating
  against the rotation of the star in the inertial frame; $f < 0$ denotes a mode
  propagating with the rotation. The emitted gravitational-wave frequency is
  $\lvert f\rvert$.
- **Amplitude rate $\gamma$ ($\mathrm{s}^{-1}$):** $\gamma > 0$ denotes
  exponential growth (Chandrasekhar-Friedman-Schutz instability) and
  $\gamma < 0$ denotes exponential damping. The amplitude $e$-folding time is
  $\tau = 1/\lvert\gamma\rvert$.
- **Branches:** labeled `counter` (counter-rotating) or `co` (co-rotating) by
  their propagation direction in the frame rotating with the star. At zero spin,
  the counter-rotating mode has $f > 0$ and the co-rotating mode has $-f$.
- **Physical constants (CGS / IAU 2015):**
  $c = 2.99792458 \times 10^{10}\,\mathrm{cm\,s^{-1}}$,
  $G = 6.67430 \times 10^{-8}\,\mathrm{cm^3\,g^{-1}\,s^{-2}}$,
  $G M_\odot = 1.3271244 \times 10^{26}\,\mathrm{cm^3\,s^{-2}}$
  ($M_\odot = 1.98840987 \times 10^{33}\,\mathrm{g}$,
  $G M_\odot / c^2 = 1.476625038 \times 10^{5}\,\mathrm{cm}$).
  All gravitational and baryon masses in `data/` are on this IAU 2015
  $G M_\odot / c^2$ scale.

## `data/sequences.csv`

Summary properties and instability onsets for the six constant-baryon-mass
sequences (Tables I and II; vertical onset lines of Figure 1; $\ell=m=3$ zero
crossings for Figure 4 guide curves). Six rows.

| Column | Unit | Description |
| --- | --- | --- |
| `eos` | — | Equation of state (`SLy4`, `Nucleonic RMF`, or `Hyperonic RMF`) |
| `M_nonrot_label_Msun` | $M_\odot$ | Nominal nonrotating mass label of the sequence (`1.8` or `1.4`) |
| `M_nonrot_Msun` | $M_\odot$ | Gravitational mass $M$ of the nonrotating member |
| `M_b_Msun` | $M_\odot$ | Fixed baryon mass $M_{\rm b}$ of the sequence |
| `R_nonrot_km` | km | Circumferential radius $R$ of the nonrotating member |
| `nu_max_Hz` | Hz | Maximum (mass-shedding) spin frequency $\nu_{\max}$ at $\Omega = \Omega_{\rm p}$ |
| `Omega_over_Omega_p_onset_l2` | — | Instability onset $(\Omega/\Omega_{\rm p})_{\rm on}$ for counter-rotating $\ell=m=2$ |
| `nu_onset_l2_Hz` | Hz | Onset spin frequency $\nu_{\rm on}$ for counter-rotating $\ell=m=2$ |
| `uncertainty_Omega_over_Omega_p_onset_l2` | — | Uncertainty in $(\Omega/\Omega_{\rm p})_{\rm on}$ for $\ell=m=2$ |
| `Omega_over_Omega_p_onset_l3` | — | Instability onset $(\Omega/\Omega_{\rm p})_{\rm on}$ for counter-rotating $\ell=m=3$ |
| `nu_onset_l3_Hz` | Hz | Onset spin frequency $\nu_{\rm on}$ for counter-rotating $\ell=m=3$ |
| `uncertainty_Omega_over_Omega_p_onset_l3` | — | Uncertainty in $(\Omega/\Omega_{\rm p})_{\rm on}$ for $\ell=m=3$ |

## `data/table_A1.csv`

Full-GR frequencies, gravitational-wave rates, and uncertainties for all 48
models across the six sequences (Table A1; Figures 1, 2, 4, and 5; Table II
values at $\Omega/\Omega_{\rm p} = 0.99$). Forty-eight rows.

| Column | Unit | Description |
| --- | --- | --- |
| `eos` | — | Equation of state (`SLy4`, `Nucleonic RMF`, or `Hyperonic RMF`) |
| `M_nonrot_Msun` | $M_\odot$ | Nominal nonrotating mass label (`1.8` or `1.4`) |
| `Omega_over_Omega_p` | — | Dimensionless spin ratio $\Omega/\Omega_{\rm p}$ |
| `spin_frequency_Hz` | Hz | Stellar spin frequency $\nu = \Omega / (2\pi)$ |
| `M_Msun` | $M_\odot$ | Gravitational mass $M$ |
| `R_e_km` | km | Equatorial circumferential radius $R_{\rm e}$ |
| `I_1e45_g_cm2` | $10^{45}\,\mathrm{g\,cm^2}$ | Moment of inertia $I = J/\Omega$, used for the published formula in Figure 2; given for $\Omega/\Omega_{\rm p} \ge 0.278$ (blank for $\Omega/\Omega_{\rm p} \le 0.267$) |
| `f_l2_counter_Hz` | Hz | Inertial-frame frequency $f$ of counter-rotating $\ell=m=2$ $f$-mode |
| `gamma_l2_counter_per_s` | $\mathrm{s}^{-1}$ | Signed rate $\gamma$ of counter-rotating $\ell=m=2$ $f$-mode |
| `rel_uncertainty_l2_counter_pct` | % | Relative rate uncertainty $\delta$ (includes nonrotating cross-code allowance in quadrature) |
| `method_l2_counter` | — | Extraction method (`pair_of_solutions` or `energy_balance`) |
| `dissipation_limit_l2_counter` | — | `extrapolated_to_zero` (44 models) or `larger_dissipation_subset` (4 models of $1.4\,M_\odot$ stars; footnote b of Table A1) |
| `f_l2_co_Hz` | Hz | Inertial-frame frequency $f$ of co-rotating $\ell=m=2$ $f$-mode |
| `gamma_l2_co_per_s` | $\mathrm{s}^{-1}$ | Signed rate $\gamma$ of co-rotating $\ell=m=2$ $f$-mode |
| `rel_uncertainty_l2_co_pct` | % | Relative rate uncertainty $\delta$ of co-rotating $\ell=m=2$ mode |
| `method_l2_co` | — | Extraction method (`pair_of_solutions`) |
| `f_l3_counter_Hz` | Hz | Inertial-frame frequency $f$ of counter-rotating $\ell=m=3$ $f$-mode |
| `gamma_l3_counter_per_s` | $\mathrm{s}^{-1}$ | Signed rate $\gamma$ of counter-rotating $\ell=m=3$ $f$-mode |
| `rel_uncertainty_l3_counter_pct` | % | Relative rate uncertainty $\delta$ of counter-rotating $\ell=m=3$ mode |
| `method_l3_counter` | — | Extraction method (`pair_of_solutions`) |

## `data/onset_scan_l2.csv`

Auxiliary counter-rotating $\ell=m=2$ frequencies near the instability onset,
used solely to construct the smooth guide curves of Figure 1. Twenty-two rows.

| Column | Unit | Description |
| --- | --- | --- |
| `eos` | — | Equation of state |
| `M_nonrot_Msun` | $M_\odot$ | Nominal nonrotating mass label (`1.8` or `1.4`) |
| `Omega_over_Omega_p` | — | Dimensionless spin ratio $\Omega/\Omega_{\rm p}$ |
| `f_l2_counter_Hz` | Hz | Inertial-frame frequency $f$ of counter-rotating $\ell=m=2$ $f$-mode |

## `data/quadrupole_estimate.csv`

Comparison of the quadrupole radiation estimate (evaluated on the full-GR mode
and frequency) against full GR for the counter-rotating $\ell=m=2$ mode across
all 48 models (Figure 3). Forty-eight rows in the same order as `table_A1.csv`.

| Column | Unit | Description |
| --- | --- | --- |
| `eos` | — | Equation of state |
| `M_nonrot_Msun` | $M_\odot$ | Nominal nonrotating mass label (`1.8` or `1.4`) |
| `Omega_over_Omega_p` | — | Dimensionless spin ratio $\Omega/\Omega_{\rm p}$ |
| `gamma_full_per_s` | $\mathrm{s}^{-1}$ | Full-GR signed rate $\gamma$ |
| `gamma_quad_per_s` | $\mathrm{s}^{-1}$ | Quadrupole-estimate signed rate $\gamma_{\rm quad}$ |
| `P_quad_over_P_full` | — | Ratio of quadrupole radiated power to full-GR radiated power |
| `E_quad_over_E_full` | — | Ratio of quadrupole mode energy to full-GR mode energy inferred from $\lvert E\rvert = P\tau/2$ |
| `gamma_quad_over_gamma_full` | — | Ratio of quadrupole-estimate rate to full-GR rate |

## `data/fixed_spacetime.csv`

Fixed-spacetime (Cowling approximation) frequencies and multipole-formula rates
for all 48 equilibrium models (Figure 5 and Sec. IV B). Forty-eight rows in the
same order as `table_A1.csv`.

| Column | Unit | Description |
| --- | --- | --- |
| `eos` | — | Equation of state |
| `M_nonrot_Msun` | $M_\odot$ | Nominal nonrotating mass label (`1.8` or `1.4`) |
| `Omega_over_Omega_p` | — | Dimensionless spin ratio $\Omega/\Omega_{\rm p}$ |
| `spin_frequency_Hz` | Hz | Stellar spin frequency $\nu = \Omega / (2\pi)$ |
| `M_Msun` | $M_\odot$ | Gravitational mass $M$ |
| `R_e_km` | km | Equatorial circumferential radius $R_{\rm e}$ |
| `f_l2_counter_Hz` | Hz | Fixed-spacetime inertial-frame frequency $f$ for counter-rotating $\ell=m=2$ (all positive, hence damped) |
| `gamma_l2_counter_multipole_per_s` | $\mathrm{s}^{-1}$ | Mass-quadrupole damping rate for $\ell=m=2$ |
| `f_l3_counter_Hz` | Hz | Fixed-spacetime inertial-frame frequency $f$ for counter-rotating $\ell=m=3$ |
| `gamma_l3_counter_multipole_per_s` | $\mathrm{s}^{-1}$ | Mass-octupole damping or growth rate for $\ell=m=3$ |

## `data/table_comparison.csv`

Comparison of the counter-rotating $\ell=m=2$ mode against Gao and Shibata
(arXiv:2611.03986) along a constant baryon-mass sequence ($M_{\rm b} = 2\,M_\odot$)
with the smoothed APR4 equation of state (Table III). Six rows.

| Column | Unit | Description |
| --- | --- | --- |
| `chi` | — | Dimensionless angular momentum $\chi = cJ/(GM^2)$ |
| `Omega_over_Omega_p` | — | Spin ratio $\Omega/\Omega_{\rm p}$ of our equilibrium star |
| `spin_frequency_this_work_Hz` | Hz | Spin frequency of our star |
| `spin_frequency_ref_Hz` | Hz | Reference spin frequency from Gao and Shibata |
| `f_ref_Hz` | Hz | Reference inertial-frame mode frequency |
| `f_this_work_Hz` | Hz | Our inertial-frame mode frequency |
| `tau_ref_s` | s | Reference amplitude damping or growth time $\tau = 1/\lvert\gamma\rvert$ |
| `tau_this_work_s` | s | Our amplitude damping or growth time $\tau = 1/\lvert\gamma\rvert$ |
| `tau_this_work_uncertainty_s` | s | Uncertainty in our $\tau$ |
| `gamma_this_work_per_s` | $\mathrm{s}^{-1}$ | Our signed rate $\gamma$ |
| `rel_uncertainty_this_work_pct` | % | Relative uncertainty of our rate |
| `method_this_work` | — | Extraction method (`pair_of_solutions` or `energy_balance`) |
| `frequency_scaled_tau_ratio` | — | $(\tau_{\rm this\,work}/\tau_{\rm ref})(\lvert f_{\rm this\,work}\rvert/\lvert f_{\rm ref}\rvert)^5$ (blank at $\chi=0$) |

## `data/table_l4.csv` and `data/onset_l4.csv`

Full-GR counter-rotating $\ell=m=4$ $f$-mode results for the three $1.4\,M_\odot$
sequences (Sec. III D): nine rapidly rotating models in `table_l4.csv` and the
three instability onsets in `onset_l4.csv`.

- `table_l4.csv` columns: `eos`, `M_nonrot_Msun` ($M_\odot$), `Omega_over_Omega_p`,
  `spin_frequency_Hz` (Hz), `M_Msun` ($M_\odot$), `R_e_km` (km),
  `f_l4_counter_Hz` (Hz), `gamma_l4_counter_per_s` ($\mathrm{s}^{-1}$),
  `rel_uncertainty_l4_counter_pct` (%).
- `onset_l4.csv` columns: `eos`, `M_nonrot_Msun` ($M_\odot$),
  `Omega_over_Omega_p_onset`, `spin_frequency_onset_Hz` (Hz),
  `uncertainty_Omega_over_Omega_p`.

## `data/eos/*.csv`

Generalized piecewise-polytropic (continuous sound speed) parameters of the two
RMF models and the smoothed APR4 comparison model:

- `data/eos/nucleonic_rmf.csv` (10 segments, nonrotating $M_{\max} = 2.11\,M_\odot$)
- `data/eos/hyperonic_rmf.csv` (12 segments, nonrotating $M_{\max} = 2.03\,M_\odot$)
- `data/eos/apr4_comparison.csv` (7 segments, smoothed APR4 for Table III)

Columns: `segment` (integer index starting at 1), `rho_min_g_cm3` and
`rho_max_g_cm3` (rest-mass density bounds in $\mathrm{g\,cm^{-3}}$, `inf` on the
last segment), `K` (polytropic coefficient in $(\mathrm{g\,cm^{-3}})^{1-\Gamma}$),
`Gamma` (dimensionless adiabatic index), `a` (dimensionless energy-density
integration constant), `Lambda_g_cm3` (pressure offset $p/c^2$ in
$\mathrm{g\,cm^{-3}}$). Full thermodynamic formulas appear in the file headers.

## `data/simulations_3d/`

Two small files copied unchanged from the open 3D nonlinear simulation record
(P. Thakur, Zenodo, `https://doi.org/10.5281/zenodo.24768688`) to reproduce
Figure A1 for the SLy4 $1.8\,M_\odot$ star at $\Omega/\Omega_{\rm p} = 0.895$:

- `FREQUENCY_TABLE.csv`: matrix-pencil frequency measurements of the co-rotating
  $\ell=m=2$ $f$-mode at three grid spacings (`0.16`, `0.125`, `0.1` $M_\odot$)
  and Richardson extrapolations to zero spacing (units: $M_\odot$, km, Hz, %).
- `m2_signals_dx0.100.csv`: time series of the $m=2$ density and Weyl-scalar
  $\Psi_4^{22}$ modes at the finest resolution (`0.1` $M_\odot$), in geometric
  units ($G = c = M_\odot = 1$; $1\,M_\odot = 4.925490947 \times 10^{-3}\,\mathrm{ms} = 1.476625\,\mathrm{km}$).
  Figure A1 uses `t_Msun` and `psi4_22_r60_re` (real part of $\Psi_4^{22}$ at
  extraction radius $r = 60\,M_\odot$, in $M_\odot^{-2}$).
