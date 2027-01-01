# Data dictionary (version 1.2.0)

All data files in `data/` are UTF-8 comma-separated value (CSV) tables with Unix
(`LF`) line endings. The equation-of-state files in `data/eos/` begin with `#`
comment lines before the column header; all other CSV tables begin with the
column header on line 1.

Version 1.2.0 changes the uncertainties of eleven rates in `table_A1.csv` (the
counter-rotating $\ell=m=2$ rates from the energy balance without footnote b) and of
two comparison times in `table_comparison.csv` ($\chi=0.55$ and $0.58$), so that they
contain the largest difference between our two ways to obtain the rates in all 13
comparisons of Sec. II F. It adds six comparisons and the column `abs_f_Hz` to
`tests_two_ways.csv` and the new file `test_fixed_spacetime_grids.csv` (Sec. IV B), giving 31
CSV tables in `data/`. No rate, no frequency and no other value changed: a cell-by-cell comparison of
every CSV table with version 1.1.0 shows exactly these changes and no others.

Version 1.1.0 leaves every numerical value from version 1.0.0 unchanged (only
one comment line in the headers of the three EOS segment files in `data/eos/`
was clarified) and adds seventeen new datasets (`onset_stars_l2.csv`,
`frequency_uncertainties.csv`,
`tests_nonrotating_one_dimensional.csv`,
`fixed_spacetime_published_formulas.csv`, `fixed_spacetime_second_modes.csv`,
`table_comparison_chi0p57.csv`, `onset_T_over_W_published_formula.csv`,
`onset_scan_l3.csv`, `onset_scan_l4.csv`,
`eos/apr4_adjusted_parameters.csv`, `onset_T_over_W.csv`,
`fixed_spacetime_l3_onset_and_growth.csv`, `formula_comparison_full_GR.csv`,
`tests_polytropes_full_GR.csv`, `tests_polytropes_fixed_spacetime.csv`,
`tests_two_ways.csv`, and `test_far_zone.csv`), giving 30 CSV tables in `data/`
that reproduce all 6 figures and all 6 tables of the paper and document the
onset interpolations, frequency uncertainties, one-dimensional checks,
comparisons, and verification tests described in Secs. II D, II F, III B,
III C, IV A, IV B, and IV C. The piecewise-polytropic parameters
of the two RMF equations of state (Sec. II A) and of the smoothed APR4
comparison star (Sec. IV A, including its three adjusted parameters beside the
published values of Read *et al.*, 2009) are in `data/eos/`. All six
`reference/figure_data/figure*_data.csv` tables (and their identical copies
written to `output/figures/`) are documented at the end of this file.

## Sign conventions and physical constants

Every linear perturbation has the space-time dependence
$\delta Q(t,r,\theta,\phi) = \mathrm{Re}[\hat Q(r,\theta)\exp(2\pi i f t + \gamma t + i m \phi)]$
with azimuthal index $m > 0$:

- **Inertial-frame frequency $f$ (Hz):** $f > 0$ denotes a mode propagating
  against the rotation of the star in the inertial frame; $f < 0$ denotes a mode
  propagating with the rotation. The emitted gravitational-wave frequency is
  $\lvert f\rvert$.
- **Rotating-frame frequency $f_{\rm r}$ (Hz):** for a counter-rotating mode,
  $f_{\rm r} = f + m\nu > 0$; for a co-rotating mode, $f_{\rm r} = \lvert f\rvert - m\nu > 0$
  (where $\nu = \Omega/(2\pi)$ is the spin frequency).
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
  $G M_\odot / c^2$ scale, **except** the native RNS equilibrium inputs used to
  evaluate published fitting formulas: `M_formula_Msun` in
  `data/formula_comparison_full_GR.csv` and
  `data/fixed_spacetime_published_formulas.csv`, `M_nonrot_formula_Msun` in
  `data/fixed_spacetime_published_formulas.csv`, and `M_onset_l2_Msun` in
  `data/onset_T_over_W_published_formula.csv` (native RNS masses lie
  $+0.0855\%$ to $+0.0865\%$ above the IAU 2015 rescaled masses, i.e.,
  $100\,(M_{\rm RNS} - M_{\rm A1})/M_{\rm A1} = +0.0855\%$ to $+0.0865\%$).
  One Julian year is $3.15576 \times 10^{7}\,\mathrm{s}$.

## `data/sequences.csv`

Summary properties and instability onsets for the six constant-baryon-mass
sequences (Tables I, II, and IV; vertical onset lines of Figure 1; $\ell=m=3$
zero crossings for Figure 4 guide curves). Six rows.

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
| `uncertainty_Omega_over_Omega_p_onset_l2` | — | Absolute uncertainty in $(\Omega/\Omega_{\rm p})_{\rm on}$ for $\ell=m=2$ (linear-minus-cubic difference plus $0.00003$ grid allowance; all $< 0.0005$, corresponding spin-frequency uncertainty $< 0.2\,\mathrm{Hz}$) |
| `Omega_over_Omega_p_onset_l3` | — | Instability onset $(\Omega/\Omega_{\rm p})_{\rm on}$ for counter-rotating $\ell=m=3$ |
| `nu_onset_l3_Hz` | Hz | Onset spin frequency $\nu_{\rm on}$ for counter-rotating $\ell=m=3$ |
| `uncertainty_Omega_over_Omega_p_onset_l3` | — | Absolute uncertainty in $(\Omega/\Omega_{\rm p})_{\rm on}$ for $\ell=m=3$ (linear-minus-quadratic difference plus $0.00003$ grid allowance; all $< 0.0005$, corresponding spin-frequency uncertainty $< 0.2\,\mathrm{Hz}$) |

## `data/table_A1.csv`

Full-GR frequencies, gravitational-wave rates, and uncertainties for all 48
models across the six sequences (Table A1; Figures 1, 2, 4, and 5; Table II
values at $\Omega/\Omega_{\rm p} = 0.99$). Forty-eight rows.

Uncertainty $\delta$ of a rate (Sec. II F): the errors from the radial grid, the
angular grid, the artificial dissipation and the outer edge of the grid, added in
quadrature, together with the largest difference from the independent calculation
without rotation ($0.054\%$ for $\ell=2$ and $0.25\%$ for $\ell=3$, the largest
rate differences in `data/tests_nonrotating_one_dimensional.csv`). For the 15
counter-rotating $\ell=m=2$ rates from the energy balance (`method_l2_counter` is
`energy_balance`) the sum also contains the choice of the spheres and, since version
1.2.0, the largest of the 13 differences between the two ways, $2.0044\%$ (largest
`rel_diff_pct` in `data/tests_two_ways.csv`). In version 1.1.0 the corresponding term
was $1.327\%$, the largest of the seven SLy4 comparisons. This changes the eleven values
with `dissipation_limit_l2_counter` equal to `extrapolated_to_zero`, which are printed
in Table A1 as 2.0, 2.0, 2.1 (SLy4, $1.4\,M_\odot$), 2.1, 2.2 (nucleonic RMF,
$1.4\,M_\odot$), 2.0, 2.0, 2.0 (hyperonic RMF, $1.8\,M_\odot$) and 2.1, 2.2, 2.3 (hyperonic RMF,
$1.4\,M_\odot$) per cent. In version 1.1.0 they were 1.3774, 1.3791, 1.4052, 1.4749, 1.5688,
1.3499, 1.3332, 1.3617, 1.4269, 1.5937 and 1.6765 per cent, printed as 1.4, 1.4, 1.4, 1.5,
1.6, 1.3, 1.3, 1.4, 1.4, 1.6 and 1.7. The four values with footnote b
(`larger_dissipation_subset`) and all other values are unchanged. With these values, 138 of the
144 uncertainties in the three $\delta$ columns are $2.3\%$ or less (Sec. III and
Conclusions); the others are $2.9\%$ and $3.4\%$ (two $\ell=m=3$ rates close to the onset) and
$4.7$--$15\%$ (the four values with footnote b).

| Column | Unit | Description |
| --- | --- | --- |
| `eos` | — | Equation of state (`SLy4`, `Nucleonic RMF`, or `Hyperonic RMF`) |
| `M_nonrot_Msun` | $M_\odot$ | Nominal nonrotating mass label (`1.8` or `1.4`) |
| `Omega_over_Omega_p` | — | Dimensionless spin ratio $\Omega/\Omega_{\rm p}$ |
| `spin_frequency_Hz` | Hz | Stellar spin frequency $\nu = \Omega / (2\pi)$ |
| `M_Msun` | $M_\odot$ | Gravitational mass $M$ |
| `R_e_km` | km | Equatorial circumferential radius $R_{\rm e}$ |
| `I_1e45_g_cm2` | $10^{45}\,\mathrm{g\,cm^2}$ | Moment of inertia $I = J/\Omega$, used for the published-formula crosses in Figure 2 (Sec. III B); 31 populated models, including all 18 models with a growing $\ell=m=2$ mode (all models with $\Omega/\Omega_{\rm p} \ge 0.2778$, rounding to $\ge 0.278$; blank for the 17 slower models with $\Omega/\Omega_{\rm p} \le 0.2666$, including all 6 nonrotating models) |
| `f_l2_counter_Hz` | Hz | Inertial-frame frequency $f$ of counter-rotating $\ell=m=2$ $f$-mode |
| `gamma_l2_counter_per_s` | $\mathrm{s}^{-1}$ | Signed rate $\gamma$ of counter-rotating $\ell=m=2$ $f$-mode |
| `rel_uncertainty_l2_counter_pct` | % | Relative rate uncertainty $\delta$ (includes the nonrotating cross-code allowance in quadrature and, for the 15 energy-balance rates, the largest difference between the two ways; see above) |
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

## `data/frequency_uncertainties.csv` *(added in v1.1.0)*

Inertial-frame frequencies $f$ and numerical uncertainties $U_f$ (Hz) for every
mode in Table A1 (48 models $\times$ 3 modes: $\ell=m=2$ counter-rotating,
$\ell=m=2$ co-rotating, and $\ell=m=3$ counter-rotating) and Table A2 (9
rapidly rotating $\ell=m=4$ counter-rotating modes of the $1.4\,M_\odot$
stars), as discussed in Sec. II F. One hundred and fifty-three rows (144 for
Table A1, then 9 for Table A2). Every frequency matches `data/table_A1.csv` or
`data/table_l4.csv`. All 135 rotating rows have $U_f < 1\,\mathrm{Hz}$ (maximum
$0.641\,\mathrm{Hz}$). For the twelve $\ell=m=2$ modes with
$\lvert f\rvert < 70\,\mathrm{Hz}$, $U_f$ has minimum $\approx 0.00528\,\mathrm{Hz}$
and maximum $\approx 0.02498\,\mathrm{Hz}$ (actual $0.005276$ to $0.024976\,\mathrm{Hz}$),
and $5\,U_f/\lvert f\rvert$ is at most $0.289\%$ ($\le 0.3\%$), largest for the
Hyperonic RMF $1.4\,M_\odot$ model at $\Omega/\Omega_{\rm p} = 0.99$
($\lvert f\rvert = 26.5\,\mathrm{Hz}$, $U_f = 0.015\,\mathrm{Hz}$).

| Column | Unit | Description |
| --- | --- | --- |
| `eos` | — | Equation of state (`SLy4`, `Nucleonic RMF`, or `Hyperonic RMF`) |
| `M_nonrot_Msun` | $M_\odot$ | Nominal nonrotating mass label (`1.8` or `1.4`) |
| `Omega_over_Omega_p` | — | Dimensionless spin ratio $\Omega/\Omega_{\rm p}$ (matching `table_A1.csv` or `table_l4.csv`) |
| `spin_frequency_Hz` | Hz | Stellar spin frequency $\nu = \Omega / (2\pi)$ (matching `table_A1.csv` or `table_l4.csv`) |
| `table` | — | Paper table (`A1` or `A2`) |
| `ell` | — | Angular index $\ell$ (`2`, `3`, or `4`, with $m = \ell$) |
| `branch` | — | Mode branch in the rotating frame (`counter` or `co`) |
| `f_Hz` | Hz | Inertial-frame frequency $f$ (matching `table_A1.csv` or `table_l4.csv`) |
| `uncertainty_f_Hz` | Hz | Numerical frequency uncertainty $U_f$ |
| `rel_uncertainty_f_pct` | % | Relative frequency uncertainty $100\,U_f / \lvert f\rvert$ |

## `data/onset_stars_l2.csv` *(added in v1.1.0)*

The 24 stars (four per sequence across all six sequences) that gave the full-GR
counter-rotating $\ell=m=2$ instability onsets and uncertainties of Tables I and
II and `data/sequences.csv` (Sec. II D). For each sequence, `f_l2_counter_Hz` is
interpolated as a cubic polynomial in `axis_ratio` ($q = r_{\rm p}/r_{\rm e}$)
through the four stars; its zero gives the onset axis ratio $q_{\rm cub}$, and
evaluating cubic polynomials in `axis_ratio` for `Omega_over_Omega_p` and
`spin_frequency_Hz` through the same four stars at $q_{\rm cub}$ reproduces all
six onsets in `data/sequences.csv` within $0.00003$ in $\Omega/\Omega_{\rm p}$
(maximum difference $2.07 \times 10^{-5}$) and within $0.02\,\mathrm{Hz}$ in
spin frequency (maximum difference $0.0052\,\mathrm{Hz}$). For the uncertainty
comparison, the straight line $f(q)$ between the two stars bracketing $f = 0$
gives $q_{\rm lin}$, and evaluating the same cubic polynomials
$(\Omega/\Omega_{\rm p})(q)$ and $\nu(q)$ at $q_{\rm lin}$ yields
$\lvert(\Omega/\Omega_{\rm p})_{\rm lin} - (\Omega/\Omega_{\rm p})_{\rm cub}\rvert + 0.00003$
(where $0.00003$ is the grid allowance), which agrees with
`uncertainty_Omega_over_Omega_p_onset_l2` in `data/sequences.csv` within
$0.00003$ (maximum difference $2.07 \times 10^{-5}$) and stays below $0.0005$
in all six sequences (maximum $0.000460$). The corresponding spin-frequency
difference $\lvert\nu_{\rm lin} - \nu_{\rm cub}\rvert$ is $0.023$–$0.117\,\mathrm{Hz}$
($0.038$–$0.126\,\mathrm{Hz}$ including the mapped grid allowance
$0.00003\,\lvert d\nu/d(\Omega/\Omega_{\rm p})\rvert$), below $0.2\,\mathrm{Hz}$
in all six sequences. Twenty-four rows.

| Column | Unit | Description |
| --- | --- | --- |
| `eos` | — | Equation of state (`SLy4`, `Nucleonic RMF`, or `Hyperonic RMF`) |
| `M_nonrot_Msun` | $M_\odot$ | Nominal nonrotating mass label (`1.8` or `1.4`) |
| `Omega_over_Omega_p` | — | Dimensionless spin ratio $\Omega/\Omega_{\rm p}$ |
| `spin_frequency_Hz` | Hz | Stellar spin frequency $\nu = \Omega / (2\pi)$ |
| `axis_ratio` | — | Polar-to-equatorial coordinate axis ratio $r_{\rm p}/r_{\rm e}$ of the RNS equilibrium star (interpolation variable) |
| `f_l2_counter_Hz` | Hz | Inertial-frame frequency $f$ of counter-rotating $\ell=m=2$ $f$-mode |
| `use` | — | Role of the model: `star calculated for the onset` (dedicated near-onset calculation) or `model of Table A1` (matches `data/table_A1.csv`) |

## `data/onset_scan_l2.csv`

Coarser scan of 22 counter-rotating $\ell=m=2$ models across all six sequences
used **only** together with `table_A1.csv` and `sequences.csv` to construct the
smooth PCHIP guide curves of Figure 1. This coarser scan is **not** used to
compute the $\ell=m=2$ instability onsets or uncertainties of Tables I and II
(those come from the four-star brackets in `data/onset_stars_l2.csv`).
Twenty-two rows.

| Column | Unit | Description |
| --- | --- | --- |
| `eos` | — | Equation of state (`SLy4`, `Nucleonic RMF`, or `Hyperonic RMF`) |
| `M_nonrot_Msun` | $M_\odot$ | Nominal nonrotating mass label (`1.8` or `1.4`) |
| `Omega_over_Omega_p` | — | Dimensionless spin ratio $\Omega/\Omega_{\rm p}$ |
| `f_l2_counter_Hz` | Hz | Inertial-frame frequency $f$ of counter-rotating $\ell=m=2$ $f$-mode |

## `data/onset_scan_l3.csv` *(added in v1.1.0)*

Additional counter-rotating $\ell=m=3$ models close to $f = 0$ across all six
sequences (three models per sequence bracketing the zero crossing; Sec. II D
and Table II). Interpolating $f(\Omega/\Omega_{\rm p})$ as a quadratic
polynomial in $\Omega/\Omega_{\rm p}$ through the three stars gives the onset
$(\Omega/\Omega_{\rm p})_{\rm quad}$, and a quadratic polynomial for
$\nu(\Omega/\Omega_{\rm p})$ through the same three stars gives $\nu_{\rm quad}$,
reproducing every full-GR $\ell=m=3$ onset in `data/sequences.csv` and Table II
to machine precision. Comparing the quadratic root against the straight line
$f(\Omega/\Omega_{\rm p})$ between the two stars bracketing $f = 0$ and adding
the grid allowance $0.00003$ reproduces `uncertainty_Omega_over_Omega_p_onset_l3`
in `data/sequences.csv` to machine precision ($4.03 \times 10^{-5}$ to
$7.35 \times 10^{-5}$, all $< 0.0005$); the corresponding spin-frequency
difference is $0.012$–$0.033\,\mathrm{Hz}$ ($0.043$–$0.058\,\mathrm{Hz}$
including the mapped grid allowance, all $< 0.2\,\mathrm{Hz}$). Eighteen rows.

| Column | Unit | Description |
| --- | --- | --- |
| `eos` | — | Equation of state (`SLy4`, `Nucleonic RMF`, or `Hyperonic RMF`) |
| `M_nonrot_Msun` | $M_\odot$ | Nominal nonrotating mass label (`1.8` or `1.4`) |
| `Omega_over_Omega_p` | — | Dimensionless spin ratio $\Omega/\Omega_{\rm p}$ |
| `spin_frequency_Hz` | Hz | Stellar spin frequency $\nu = \Omega / (2\pi)$ |
| `f_l3_counter_Hz` | Hz | Inertial-frame frequency $f$ of counter-rotating $\ell=m=3$ $f$-mode |

## `data/onset_scan_l4.csv` *(added in v1.1.0)*

Additional counter-rotating $\ell=m=4$ models close to $f = 0$ for the three
$1.4\,M_\odot$ sequences (three models per sequence bracketing the zero
crossing; Sec. II D and Table II). The $\ell=m=4$ mode was calculated only for
the three $1.4\,M_\odot$ sequences. Interpolating $f(\Omega/\Omega_{\rm p})$
and $\nu(\Omega/\Omega_{\rm p})$ as quadratic polynomials in
$\Omega/\Omega_{\rm p}$ through the three stars reproduces every full-GR
$\ell=m=4$ onset in `data/onset_l4.csv` and Table II to machine precision.
Comparing the quadratic root against the straight line between the two stars
bracketing $f = 0$ and adding the grid allowance $0.00003$ reproduces
`uncertainty_Omega_over_Omega_p` in `data/onset_l4.csv` to machine precision
($6.20 \times 10^{-5}$ to $6.49 \times 10^{-5}$, all $< 0.0005$); the
corresponding spin-frequency difference is $0.022$–$0.035\,\mathrm{Hz}$
($0.061$–$0.068\,\mathrm{Hz}$ including the mapped grid allowance, all
$< 0.2\,\mathrm{Hz}$). Nine rows.

| Column | Unit | Description |
| --- | --- | --- |
| `eos` | — | Equation of state (`SLy4`, `Nucleonic RMF`, or `Hyperonic RMF`) |
| `M_nonrot_Msun` | $M_\odot$ | Nominal nonrotating mass label (`1.4`) |
| `Omega_over_Omega_p` | — | Dimensionless spin ratio $\Omega/\Omega_{\rm p}$ |
| `spin_frequency_Hz` | Hz | Stellar spin frequency $\nu = \Omega / (2\pi)$ |
| `f_l4_counter_Hz` | Hz | Inertial-frame frequency $f$ of counter-rotating $\ell=m=4$ $f$-mode |

## `data/quadrupole_estimate.csv`

Comparison of the quadrupole radiation estimate (evaluated on the full-GR mode
and frequency) against full GR for the counter-rotating $\ell=m=2$ mode across
all 48 models (Figure 3 and Sec. III C). Forty-eight rows in the same order as
`table_A1.csv`. The rate ratio lies within $10.0\%$ of unity for 39 models and
within $10.15\%$ ("within about $10\%$") for 40 models (row 31, Nucleonic RMF
$1.4\,M_\odot$ at $\Omega/\Omega_{\rm p} = 0.960641$, gives $0.898573$, i.e.,
$10.14\%$ below full GR), while the 8 high outliers ($1.8\,M_\odot$) lie
$10.73\%$–$33.72\%$ above full GR.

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
with the smoothed APR4 equation of state (Sec. IV A and Table III, including
the reference and present spin frequencies; day-scale times are printed in
Table III with the unit `d`). The parameters of the smoothed APR4 equation of
state used for this comparison star are in `data/eos/apr4_comparison.csv`. Six
rows.

The two rows with `method_this_work` equal to `energy_balance` ($\chi=0.55$ and
$0.58$, $|f|=53$ and $59\,\mathrm{Hz}$) have an uncertainty that contains, in
quadrature, the largest difference between the two ways to obtain the rates,
$2.0044\%$ (`data/tests_two_ways.csv`), in place of $1.327\%$ in version 1.1.0. Their relative
uncertainties are now $2.0351\%$ and $2.0063\%$ (version 1.1.0: $1.3730\%$ and $1.3299\%$), and
the uncertainties of the times $2.0351\%$ of $208.1\,\mathrm{d}$ and $2.0063\%$ of $118.4\,\mathrm{d}$
are printed in Table III as 208(4) d and 118(2) d (version 1.1.0: 208(3) d and 118(2) d). The
rates and times themselves and the four other rows are unchanged.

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
| `frequency_scaled_tau_ratio` | — | $(\tau_{\rm this\,work}/\tau_{\rm ref})(\lvert f_{\rm this\,work}\rvert/\lvert f_{\rm ref}\rvert)^5$ (blank on the $\chi=0$ row because the EOS is adjusted to match the nonrotating reference star, so no scaled ratio is reported in Table III) |

## `data/table_comparison_chi0p57.csv` *(added in v1.1.0)*

Calibration spin frequency at dimensionless spin $\chi = cJ/(GM^2) = 0.57$
along the $M_{\rm b} = 2\,M_\odot$ smoothed APR4 sequence used to fix the third
adjusted equation-of-state parameter (Sec. IV A; reference spin frequency
$1165.9\,\mathrm{Hz}$ from Fig. 2 of Gao and Shibata, ours $1166.0\,\mathrm{Hz}$).
Stored beside `data/table_comparison.csv` because $\chi = 0.57$ is not a mode
row of Table III. One row.

| Column | Unit | Description |
| --- | --- | --- |
| `chi` | — | Dimensionless angular momentum $\chi = cJ/(GM^2)$ (`0.57`) |
| `M_b_Msun` | $M_\odot$ | Fixed baryon mass $M_{\rm b}$ (`2.0`) |
| `M_this_work_Msun` | $M_\odot$ | Gravitational mass $M$ of our equilibrium star at $\chi = 0.57$ |
| `M_first_law_ref_Msun` | $M_\odot$ | First-law reference gravitational mass $M$ integrated along the reference sequence |
| `spin_frequency_ref_Hz` | Hz | Reference spin frequency from Gao and Shibata (`1165.853`, rounds to `1165.9`) |
| `spin_frequency_this_work_Hz` | Hz | Spin frequency of our equilibrium star (`1166.014`, rounds to `1166.0`) |
| `spin_diff_Hz` | Hz | Difference $\nu_{\rm this\,work} - \nu_{\rm ref}$ (`0.161` from the three-decimal values) |
| `spin_rel_diff_pct` | % | Relative difference $100\,(\nu_{\rm this\,work} - \nu_{\rm ref})/\nu_{\rm ref}$ (`+0.014%`) |

## `data/table_l4.csv` and `data/onset_l4.csv`

Full-GR counter-rotating $\ell=m=4$ $f$-mode results for the three $1.4\,M_\odot$
sequences (Sec. III D, Table II, and Table A2): nine rapidly rotating models in
`data/table_l4.csv` and the three instability onsets in `data/onset_l4.csv`.

Columns of `data/table_l4.csv` (9 rows):

| Column | Unit | Description |
| --- | --- | --- |
| `eos` | — | Equation of state (`SLy4`, `Nucleonic RMF`, or `Hyperonic RMF`) |
| `M_nonrot_Msun` | $M_\odot$ | Nominal nonrotating mass label (`1.4`) |
| `Omega_over_Omega_p` | — | Dimensionless spin ratio $\Omega/\Omega_{\rm p}$ |
| `spin_frequency_Hz` | Hz | Stellar spin frequency $\nu = \Omega / (2\pi)$ |
| `M_Msun` | $M_\odot$ | Gravitational mass $M$ |
| `R_e_km` | km | Equatorial circumferential radius $R_{\rm e}$ |
| `f_l4_counter_Hz` | Hz | Inertial-frame frequency $f$ of counter-rotating $\ell=m=4$ $f$-mode |
| `gamma_l4_counter_per_s` | $\mathrm{s}^{-1}$ | Signed rate $\gamma$ of counter-rotating $\ell=m=4$ $f$-mode (all positive, growing) |
| `rel_uncertainty_l4_counter_pct` | % | Relative uncertainty $\delta$ of the rate $\gamma$ of the counter-rotating $\ell=m=4$ mode |

Columns of `data/onset_l4.csv` (3 rows):

| Column | Unit | Description |
| --- | --- | --- |
| `eos` | — | Equation of state (`SLy4`, `Nucleonic RMF`, or `Hyperonic RMF`) |
| `M_nonrot_Msun` | $M_\odot$ | Nominal nonrotating mass label (`1.4`) |
| `Omega_over_Omega_p_onset` | — | Instability onset $(\Omega/\Omega_{\rm p})_{\rm on}$ for counter-rotating $\ell=m=4$ |
| `spin_frequency_onset_Hz` | Hz | Onset spin frequency $\nu_{\rm on}$ for counter-rotating $\ell=m=4$ |
| `uncertainty_Omega_over_Omega_p` | — | Absolute uncertainty in $(\Omega/\Omega_{\rm p})_{\rm on}$ (linear-minus-quadratic difference plus $0.00003$ grid allowance) |

## `data/onset_T_over_W.csv` *(added in v1.1.0)*

Ratio $T/\lvert W\rvert$ of rotational kinetic energy to gravitational binding
energy along the six constant-baryon-mass sequences, evaluated by PCHIP
interpolation from the RNS equilibrium sequences at the full-GR $\ell=m=2$
onset, at the full-GR $\ell=m=3$ onset, and at $\Omega/\Omega_{\rm p} = 0.99$
(Table IV and Sec. IV C). Six rows.

| Column | Unit | Description |
| --- | --- | --- |
| `eos` | — | Equation of state (`SLy4`, `Nucleonic RMF`, or `Hyperonic RMF`) |
| `M_nonrot_label_Msun` | $M_\odot$ | Nominal nonrotating mass label of the sequence (`1.8` or `1.4`) |
| `T_over_W_onset_l2` | — | Ratio $T/\lvert W\rvert$ at the full-GR $\ell=m=2$ instability onset |
| `T_over_W_onset_l3` | — | Ratio $T/\lvert W\rvert$ at the full-GR $\ell=m=3$ instability onset |
| `T_over_W_at_0p99` | — | Ratio $T/\lvert W\rvert$ at $\Omega/\Omega_{\rm p} = 0.99$ |

## `data/onset_T_over_W_published_formula.csv` *(added in v1.1.0)*

Comparison of the $\ell=m=2$ instability onset ratio $T/\lvert W\rvert$ from
the published relativistic fitting formula of Morsink, Stergioulas, and
Blattnig (Astrophys. J. **510**, 854, 1999),
$(T/\lvert W\rvert)_{\rm formula} = 0.115 - 0.048\,M_{\rm onset}/M_{\max}$,
against our full-GR onset values in `data/onset_T_over_W.csv` across all six
constant-baryon-mass sequences (Sec. IV C). Here $M_{\rm onset}$ is the RNS
gravitational mass of the sequence at the full-GR $\ell=m=2$ onset and
$M_{\max}$ is the largest nonrotating gravitational mass of the equation of
state ($2.04\,M_\odot$ for SLy4, $2.11\,M_\odot$ for Nucleonic RMF, and
$2.03\,M_\odot$ for Hyperonic RMF). Our full-GR value is larger in all six
sequences, with the published formula lying $14.1\%$ to $21.6\%$ ($14$–$22\%$)
below ours. Six rows.

| Column | Unit | Description |
| --- | --- | --- |
| `eos` | — | Equation of state (`SLy4`, `Nucleonic RMF`, or `Hyperonic RMF`) |
| `M_nonrot_label_Msun` | $M_\odot$ | Nominal nonrotating mass label of the sequence (`1.8` or `1.4`) |
| `M_onset_l2_Msun` | $M_\odot$ | Native RNS gravitational mass $M_{\rm onset}$ at the full-GR $\ell=m=2$ instability onset |
| `M_max_nonrot_Msun` | $M_\odot$ | Largest nonrotating gravitational mass $M_{\max}$ of the equation of state |
| `T_over_W_onset_l2_formula` | — | Onset $T/\lvert W\rvert$ from Morsink, Stergioulas, and Blattnig (1999): $0.115 - 0.048\,M_{\rm onset}/M_{\max}$ |
| `T_over_W_onset_l2_ours` | — | Our full-GR onset $T/\lvert W\rvert$ for $\ell=m=2$ (matching `T_over_W_onset_l2` in `data/onset_T_over_W.csv`) |
| `rel_diff_pct` | % | Relative difference $100\,[(T/\lvert W\rvert)_{\rm formula} - (T/\lvert W\rvert)_{\rm ours}] / (T/\lvert W\rvert)_{\rm ours}$ (negative; formula lies $14.1\%$–$21.6\%$ below ours) |

## `data/fixed_spacetime_l3_onset_and_growth.csv` *(added in v1.1.0)*

Comparison of the counter-rotating $\ell=m=3$ instability onset, fixed-spacetime
frequency $f$, and growth time $\tau$ at $\Omega/\Omega_{\rm p} = 0.99$ between
full GR and a fixed spacetime (Table IV and Sec. IV B). For the two
$1.4\,M_\odot$ RMF stars, where two neighboring fixed-spacetime modes share the
character of the $f$-mode at $\Omega/\Omega_{\rm p} = 0.99$, both the primary
tracked branch (shown in Figure 5) and the second mode (shown in parentheses in
Table IV) are given. Six rows.

| Column | Unit | Description |
| --- | --- | --- |
| `eos` | — | Equation of state (`SLy4`, `Nucleonic RMF`, or `Hyperonic RMF`) |
| `M_nonrot_label_Msun` | $M_\odot$ | Nominal nonrotating mass label of the sequence (`1.8` or `1.4`) |
| `Omega_over_Omega_p_onset_l3_full_GR` | — | Full-GR onset $(\Omega/\Omega_{\rm p})_{\rm on}$ of counter-rotating $\ell=m=3$ |
| `Omega_over_Omega_p_onset_l3_fixed_spacetime` | — | Fixed-spacetime onset $(\Omega/\Omega_{\rm p})_{\rm on}$ of counter-rotating $\ell=m=3$ |
| `nu_onset_l3_fixed_spacetime_Hz` | Hz | Fixed-spacetime onset spin frequency $\nu_{\rm on}$ of counter-rotating $\ell=m=3$ |
| `f_0p99_full_GR_Hz` | Hz | Full-GR inertial-frame frequency $f$ at $\Omega/\Omega_{\rm p} = 0.99$ |
| `tau_0p99_full_GR_s` | s | Full-GR amplitude growth time $\tau$ at $\Omega/\Omega_{\rm p} = 0.99$ |
| `f_0p99_fixed_spacetime_Hz` | Hz | Fixed-spacetime inertial-frame frequency $f$ at $\Omega/\Omega_{\rm p} = 0.99$ (tracked branch; column `$f$ (Hz), fixed` of Table IV) |
| `tau_0p99_fixed_spacetime_s` | s | Fixed-spacetime amplitude growth time $\tau$ at $\Omega/\Omega_{\rm p} = 0.99$ (tracked branch; column `$\tau$, fixed` of Table IV) |
| `tau_ratio_0p99_fixed_over_full_GR` | — | Unrounded growth-time ratio $\tau_{\rm fixed}/\tau_{\rm full\,GR}$ at $\Omega/\Omega_{\rm p} = 0.99$ (column `Ratio` of Table IV) |
| `f_0p99_fixed_spacetime_second_mode_Hz` | Hz | Fixed-spacetime inertial-frame frequency $f$ of the second mode at $\Omega/\Omega_{\rm p} = 0.99$ (shown in parentheses in Table IV; blank on the 2 SLy4 rows, which have no second mode with $s_K > 0.1$, and on the 2 $1.8\,M_\odot$ RMF rows, whose second modes are listed in `data/fixed_spacetime_second_modes.csv`) |
| `tau_0p99_fixed_spacetime_second_mode_s` | s | Fixed-spacetime amplitude growth time $\tau$ of the second mode at $\Omega/\Omega_{\rm p} = 0.99$ (shown in parentheses in Table IV; blank on the 4 rows not shown in parentheses in Table IV) |
| `tau_ratio_0p99_second_mode_fixed_over_full_GR` | — | Unrounded growth-time ratio $\tau_{\rm fixed,2}/\tau_{\rm full\,GR}$ of the second mode (shown in parentheses in Table IV; blank on the 4 rows not shown in parentheses in Table IV) |

## `data/fixed_spacetime_published_formulas.csv` *(added in v1.1.0)*

Inertial-frame frequencies of the counter-rotating $\ell=m=2$ $f$-mode for all
48 models evaluated from the two published fixed-spacetime (Cowling) fitting
formulas cited in Sec. IV B: Doneva *et al.* (Phys. Rev. D **88**, 044052,
2013, Eqs. (21), (25), and (29), evaluated both with their Eq. (29) Kepler
frequency $\nu_{\rm K}$ and with our exact sequence $\nu_{\max}$) and Doneva
and Kokkotas (Phys. Rev. D **92**, 124004, 2015, Eq. (2) and Table I), listed
beside our own fixed-spacetime (`data/fixed_spacetime.csv`) and full-GR
(`data/table_A1.csv`) frequencies. For the 42 rotating models, `M_formula_Msun`
and `I_formula_1e45_g_cm2` match the RNS equilibrium values in
`data/formula_comparison_full_GR.csv`; for the 6 nonrotating models,
`I_formula_1e45_g_cm2` is linearly extrapolated in $(\Omega/\Omega_{\rm p})^2$
from the two slowest rotating models of each sequence. Every inertial-frame
frequency from both published formulas remains strictly positive across all 48
models (no sign change and therefore no instability onset in any of the six
sequences). Forty-eight rows in the same order as `table_A1.csv`.

| Column | Unit | Description |
| --- | --- | --- |
| `eos` | — | Equation of state (`SLy4`, `Nucleonic RMF`, or `Hyperonic RMF`) |
| `M_nonrot_Msun` | $M_\odot$ | Nominal nonrotating mass label (`1.8` or `1.4`) |
| `Omega_over_Omega_p` | — | Dimensionless spin ratio $\Omega/\Omega_{\rm p}$ (matching `table_A1.csv`) |
| `spin_frequency_Hz` | Hz | Stellar spin frequency $\nu = \Omega/(2\pi)$ (matching `table_A1.csv`) |
| `M_formula_Msun` | $M_\odot$ | RNS gravitational mass $M$ entering the Doneva and Kokkotas (2015) formula |
| `I_formula_1e45_g_cm2` | $10^{45}\,\mathrm{g\,cm^2}$ | RNS moment of inertia $I$ entering the Doneva and Kokkotas (2015) formula (linearly extrapolated in $(\Omega/\Omega_{\rm p})^2$ to zero spin for the 6 nonrotating models) |
| `M_nonrot_formula_Msun` | $M_\odot$ | Nonrotating RNS gravitational mass $M_0$ entering the Doneva *et al.* (2013) formula |
| `R_nonrot_km` | km | Nonrotating circumferential radius $R_0$ entering the Doneva *et al.* (2013) formula |
| `nu_max_Hz` | Hz | Exact sequence maximum spin frequency $\nu_{\max}$ (matching `sequences.csv`) |
| `f_l2_counter_doneva2013_eq29_nuK_Hz` | Hz | Counter-rotating $\ell=m=2$ inertial-frame frequency from Doneva *et al.* (2013) using their Eq. (29) $\nu_{\rm K}$ (all $> 0$) |
| `f_l2_counter_doneva2013_exact_nu_max_Hz` | Hz | Counter-rotating $\ell=m=2$ inertial-frame frequency from Doneva *et al.* (2013) using exact $\nu_{\max}$ (all $> 0$) |
| `f_l2_counter_doneva2015_Hz` | Hz | Counter-rotating $\ell=m=2$ inertial-frame frequency from Doneva and Kokkotas (2015) Eq. (2) (all $> 0$) |
| `f_l2_counter_fixed_spacetime_ours_Hz` | Hz | Our fixed-spacetime inertial-frame frequency (matching `fixed_spacetime.csv`) |
| `f_l2_counter_full_GR_ours_Hz` | Hz | Our full-GR inertial-frame frequency (matching `table_A1.csv`) |

## `data/fixed_spacetime_second_modes.csv` *(added in v1.1.0)*

Second fixed-spacetime counter-rotating $\ell=m=3$ modes at
$\Omega/\Omega_{\rm p} = 0.99$ in the four RMF stars (Sec. IV B and Table IV),
where two neighboring branches share the character of the $f$-mode (measured by
the kinetic-norm overlap $s_K$ with the previous unmixed model of the
sequence). All four rows store unrounded frequencies, growth times in seconds,
and kinetic-norm character shares $s_K$, so that every growth-time factor
(`tau_ratio_primary_fixed_over_full_GR` and
`tau_ratio_second_mode_fixed_over_full_GR`) equals the quotient of the two
times in the same row to machine precision, and
`ratio_change_second_vs_primary_pct` follows directly from the two ratios. For
the two $1.4\,M_\odot$ RMF stars, the second mode appears in parentheses in
Table IV (`-234.0` Hz, `3.8` yr, ratio `500` for Nucleonic RMF; `-216.9` Hz,
`7.4` yr, ratio `800` for Hyperonic RMF) and matches
`data/fixed_spacetime_l3_onset_and_growth.csv`. For the two $1.8\,M_\odot$ RMF
stars, a second mode shares the $f$-mode character, too (`0.192` and `0.153`,
beside `0.264` and `0.158` in the two $1.4\,M_\odot$ RMF stars), and changes the growth-time factor against full GR by up to about
26%: `+26.23%` (`16.826` vs `13.329`, $\tau = 77507.3\,\mathrm{s} = 21.53\,\mathrm{h}$)
for Nucleonic RMF and `-4.63%` (`19.579` vs `20.529`,
$\tau = 116533.3\,\mathrm{s} = 32.37\,\mathrm{h}$) for Hyperonic RMF. Four rows.

| Column | Unit | Description |
| --- | --- | --- |
| `eos` | — | Equation of state (`Nucleonic RMF` or `Hyperonic RMF`) |
| `M_nonrot_Msun` | $M_\odot$ | Nominal nonrotating mass label (`1.8` or `1.4`) |
| `Omega_over_Omega_p` | — | Dimensionless spin ratio $\Omega/\Omega_{\rm p}$ (`0.99`) |
| `ell` | — | Angular index $\ell=m$ (`3`) |
| `branch` | — | Mode branch (`counter`) |
| `tau_full_GR_s` | s | Full-GR amplitude growth time $\tau$ at $\Omega/\Omega_{\rm p} = 0.99$ |
| `f_primary_mode_Hz` | Hz | Primary tracked fixed-spacetime inertial-frame frequency (shown in Fig. 5 and Table IV) |
| `tau_primary_mode_s` | s | Primary tracked fixed-spacetime growth time |
| `f_mode_character_share_primary` | — | Kinetic-norm overlap $s_K$ of the primary mode with the previous unmixed model |
| `tau_ratio_primary_fixed_over_full_GR` | — | Ratio $\tau_{\rm fixed,primary}/\tau_{\rm full\,GR}$ |
| `f_second_mode_Hz` | Hz | Second fixed-spacetime mode inertial-frame frequency (in parentheses in Table IV for $1.4\,M_\odot$) |
| `tau_second_mode_s` | s | Second fixed-spacetime mode amplitude growth time |
| `f_mode_character_share_second_mode` | — | Kinetic-norm overlap $s_K$ of the second mode with the previous unmixed model |
| `tau_ratio_second_mode_fixed_over_full_GR` | — | Ratio $\tau_{\rm fixed,second}/\tau_{\rm full\,GR}$ |
| `ratio_change_second_vs_primary_pct` | % | Relative change $100\,(\tau_{\rm ratio,second} - \tau_{\rm ratio,primary})/\tau_{\rm ratio,primary}$ |
| `shown_in_table4_parentheses` | — | `yes` for the two $1.4\,M_\odot$ RMF stars (shown in parentheses in Table IV), `no` for the two $1.8\,M_\odot$ RMF stars |

## `data/formula_comparison_full_GR.csv` *(added in v1.1.0)*

Comparison of our full-GR $f$-mode frequencies for all 42 rotating equilibrium
models (six sequences $\times$ seven rotating models) and three modes
($\ell=m=2$ counter-rotating, $\ell=m=2$ co-rotating, and $\ell=m=3$
counter-rotating) against the sequence-free universal formula of Krüger (2026,
arXiv:2612.28737, Eq. (12) with the coefficients of Tables IX and X), as
summarized in Sec. IV A of the paper. One hundred and twenty-six rows
(42 models $\times$ 3 modes).

With $\bar{M} = M/M_\odot$, $I_{45} = I/(10^{45}\,\mathrm{g\,cm^2})$,
$\eta = \sqrt{\bar{M}^3 / I_{45}}$, and
$\hat{\Omega} = \bar{M}\,(\Omega/\mathrm{kHz}) = \bar{M}\,(2\pi\nu / 1000\,\mathrm{Hz})$,
Krüger's Eq. (12) gives the inertial-frame frequency
$\sigma_{\rm i} = (1000\,\mathrm{Hz}/\bar{M})\sum_{k=0}^{2}(c_k + d_k\eta + e_k\eta^2)\hat{\Omega}^k$,
which is positive for the co-rotating branch and signed (positive below CFS
onset, negative above) for the counter-rotating branches. In our sign convention,
$f_{\rm inertial,formula} = \sigma_{\rm i}$ for `counter` and $-\sigma_{\rm i}$
for `co`. In the rotating frame, both frequencies are positive:
$f_{\rm r} = f + m\nu$ for `counter` and $f_{\rm r} = \lvert f\rvert - m\nu$ for
`co`, so the signed deviation
$\Delta f = f_{\rm r,formula} - f_{\rm r,ours}$ is identical in magnitude and
sign to $\sigma_{\rm i,formula} - \sigma_{\rm i,ours}$. Across the 42 rotating
models, the root-mean-square deviations are 20~Hz (1.0\%), 13~Hz (2.5\%), and
95~Hz (4.1\%) for the $\ell=m=2$ counter-rotating, $\ell=m=2$ co-rotating, and
$\ell=m=3$ counter-rotating modes, respectively.

Note on equilibrium inputs: `M_formula_Msun` and `I_formula_1e45_g_cm2` are the
gravitational mass and moment of inertia directly from the RNS equilibrium code
(matching the mass and moment-of-inertia scale used by Krüger 2026 and providing
$I$ for all 42 rotating models, including the 11 slowest models where
`I_1e45_g_cm2` in `table_A1.csv` is blank). Relative to the IAU 2015
$GM_\odot/c^2$-rescaled values in `table_A1.csv`, the native RNS masses are
slightly larger: $100\,(M_{\rm RNS} - M_{\rm A1})/M_{\rm A1} = +0.0855\%$ to
$+0.0865\%$ (equivalently $100\,(M_{\rm A1} - M_{\rm RNS})/M_{\rm RNS} = -0.0864\%$
to $-0.0854\%$), while the moments of inertia satisfy
$100\,(I_{\rm RNS} - I_{\rm A1})/I_{\rm A1} = -0.0126\%$ to $+0.0082\%$ (up to
$0.013\%$ in magnitude across the 31 models with populated `I_1e45_g_cm2`).

| Column | Unit | Description |
| --- | --- | --- |
| `eos` | — | Equation of state (`SLy4`, `Nucleonic RMF`, or `Hyperonic RMF`) |
| `M_nonrot_label_Msun` | $M_\odot$ | Nominal nonrotating mass label of the sequence (`1.8` or `1.4`) |
| `Omega_over_Omega_p` | — | Dimensionless spin ratio $\Omega/\Omega_{\rm p}$ (matching `table_A1.csv`) |
| `M_formula_Msun` | $M_\odot$ | Gravitational mass $M$ (RNS equilibrium value) entering Eq. (12) |
| `I_formula_1e45_g_cm2` | $10^{45}\,\mathrm{g\,cm^2}$ | Moment of inertia $I$ (RNS equilibrium value) entering Eq. (12) |
| `spin_frequency_Hz` | Hz | Stellar spin frequency $\nu = \Omega/(2\pi)$ entering Eq. (12) via $\Omega = 2\pi\nu$ (matching `table_A1.csv`) |
| `ell` | — | Angular index $\ell$ (`2` or `3`, with $m = \ell$) |
| `branch` | — | Mode branch in the rotating frame (`counter` or `co`) |
| `f_inertial_ours_Hz` | Hz | Our full-GR inertial-frame frequency $f$ in our sign convention (matching `table_A1.csv`) |
| `f_inertial_formula_Hz` | Hz | Inertial-frame frequency from Krüger (2026, Eq. 12) in our sign convention ($+\sigma_{\rm i}$ for `counter`, $-\sigma_{\rm i}$ for `co`) |
| `f_rot_ours_Hz` | Hz | Our positive rotating-frame frequency $f_{\rm r}$ ($f + m\nu$ for `counter`, $\lvert f\rvert - m\nu$ for `co`) |
| `f_rot_formula_Hz` | Hz | Positive rotating-frame frequency $f_{\rm r,formula}$ from Krüger (2026, Eq. 12) ($\sigma_{\rm i} + m\nu$ for `counter`, $\sigma_{\rm i} - m\nu$ for `co`) |
| `diff_Hz` | Hz | Signed frequency difference $f_{\rm r,formula} - f_{\rm r,ours}$ (equivalently $\sigma_{\rm i,formula} - \sigma_{\rm i,ours}$) |
| `rel_diff_pct` | % | Relative difference in the rotating frame, $100\,(f_{\rm r,formula} - f_{\rm r,ours}) / f_{\rm r,ours}$ |

## `data/tests_nonrotating_one_dimensional.csv` *(added in v1.1.0)*

Comparison of our two-dimensional full-GR frequencies and damping rates for the
six nonrotating stars ($\ell=2$ and $\ell=3$) against an independent
one-dimensional calculation using the method of Detweiler and Lindblom
(Astrophys. J. **292**, 12, 1985), as reported in Sec. II F. Twelve rows (six
sequences $\times$ two multipoles). Every `f_ours_Hz` and `gamma_ours_per_s`
matches the $\Omega/\Omega_{\rm p} = 0$ rows of `data/table_A1.csv`. Both the
one-dimensional frequencies and damping rates are populated for all 12 rows:
frequencies agree with maximum $\approx 0.01692\%$ for $\ell=2$ and
$\approx 0.02260\%$ for $\ell=3$ (all 12 below $0.03\%$), and damping rates
agree with maximum $\approx 0.05411\%$ for $\ell=2$ (actual $0.054108\%$,
rounding to $0.054\%$) and maximum $\approx 0.25383\%$ for $\ell=3$ (actual
$0.253834\%$, rounding to $0.25\%$).

| Column | Unit | Description |
| --- | --- | --- |
| `eos` | — | Equation of state (`SLy4`, `Nucleonic RMF`, or `Hyperonic RMF`) |
| `M_nonrot_Msun` | $M_\odot$ | Nominal nonrotating mass label (`1.8` or `1.4`) |
| `ell` | — | Angular index $\ell$ (`2` or `3`) |
| `f_1d_Hz` | Hz | Frequency from the independent one-dimensional full-GR calculation (populated for all 12 rows, $\ell=2$ and $\ell=3$) |
| `f_ours_Hz` | Hz | Our two-dimensional full-GR frequency (matching `table_A1.csv` at zero spin) |
| `f_rel_diff_pct` | % | Relative frequency difference $100\,(f_{\rm ours} - f_{\rm 1D}) / f_{\rm 1D}$ (all 12 rows below $0.03\%$ in magnitude) |
| `gamma_1d_per_s` | $\mathrm{s}^{-1}$ | Signed damping rate $\gamma < 0$ from the independent one-dimensional calculation |
| `gamma_ours_per_s` | $\mathrm{s}^{-1}$ | Our signed damping rate $\gamma < 0$ (matching `table_A1.csv` at zero spin) |
| `gamma_rel_diff_pct` | % | Relative rate difference $100\,(\gamma_{\rm ours} - \gamma_{\rm 1D}) / \gamma_{\rm 1D}$ |

## `data/tests_polytropes_full_GR.csv` *(added in v1.1.0)*

Published and our full-GR oscillation frequencies for the twelve $\Gamma = 2$
polytropic stars (`BU0`–`BUK`), compared against Krüger and Kokkotas (2020,
Tables V and VII), as described in Sec. II F: 23 $\ell=m=2$ $f$-mode
frequencies (one for the nonrotating star `BU0` and counter-/co-rotating pairs
for the eleven rotating stars `BU1`–`BUK`) plus the $\ell=2$ $p_1$-mode of
`BU0`. Twenty-four rows.

| Column | Unit | Description |
| --- | --- | --- |
| `star` | — | Polytropic star label (`BU0` through `BUK`) |
| `mode` | — | Mode type (`f` or `p1`) |
| `branch` | — | Mode branch (`nonrotating`, `counter`, or `co`) |
| `f_published_Hz` | Hz | Published inertial-frame frequency from Krüger and Kokkotas (2020) |
| `f_ours_grid_3120x50_Hz` | Hz | Our inertial-frame frequency on the reference grid ($3120 \times 50$) |
| `diff_grid_3120x50_Hz` | Hz | Difference $f_{\rm ours,3120\times50} - f_{\rm published}$ |
| `f_ours_finer_grids_Hz` | Hz | Our inertial-frame frequency extrapolated from finer grids |
| `uncertainty_finer_grids_Hz` | Hz | Grid-extrapolation uncertainty on finer grids |
| `diff_finer_grids_Hz` | Hz | Difference $f_{\rm ours,finer} - f_{\rm published}$ |

## `data/tests_polytropes_fixed_spacetime.csv` *(added in v1.1.0)*

Published and our fixed-spacetime (Cowling) frequencies for the five polytropic
stars (`ZinkS0`–`ZinkS4`) of Zink *et al.* (2010) (20 $\ell=m=2$ and $\ell=m=3$
rotating-frame frequencies), plus 12 nonrotating $\ell=2,3$ frequencies of our
six realistic-EOS stars compared against an independent one-dimensional code,
as reported in Sec. IV B. Thirty-two rows.

| Column | Unit | Description |
| --- | --- | --- |
| `test_group` | — | Test set (`zink2010_polytropes` or `nonrotating_1d_check`) |
| `star` | — | Star label (`ZinkS0`–`ZinkS4` or sequence EOS and nonrotating mass) |
| `ell` | — | Angular index $\ell$ (`2` or `3`; $m = \ell$ for rotating modes) |
| `branch` | — | Mode branch (`counter`, `co`, or `nonrotating`) |
| `spin_frequency_ref_Hz` | Hz | Reference spin frequency $\nu$ (Zink *et al.* 2010 or `0.0` for nonrotating) |
| `spin_frequency_ours_Hz` | Hz | Spin frequency $\nu$ of our equilibrium star |
| `f_rot_ref_Hz` | Hz | Reference rotating-frame frequency $f_{\rm r}$ (published or 1D code) |
| `f_rot_ours_Hz` | Hz | Our rotating-frame frequency $f_{\rm r}$ |
| `rel_diff_pct` | % | Relative difference $100\,(f_{\rm r,ours} - f_{\rm r,ref}) / f_{\rm r,ref}$ |
| `f_inertial_ref_Hz` | Hz | Reference inertial-frame frequency $f$ in our sign convention |
| `f_inertial_ours_Hz` | Hz | Our inertial-frame frequency $f$ in our sign convention |
| `ref_uncertainty_Hz` | Hz | Quoted uncertainty of the published frequency in Zink *et al.* (2010) (blank on all 12 `nonrotating_1d_check` rows, where the reference is an exact 1D eigenvalue calculation with no published uncertainty bar) |

## `data/tests_two_ways.csv` *(added in v1.1.0; six rows and the column `abs_f_Hz` added in v1.2.0)*

Ratios of the full-GR damping and growth rates obtained from our two ways
(energy balance, Eq. (3), divided by the outgoing/incoming pair of solutions,
Eq. (2)) for the 13 $\ell=m=2$ rates of rotating stars for which both ways are reliable
(Sec. II F): seven of the SLy4 stars of version 1.1.0 at
$\Omega/\Omega_{\rm p} = 0.352$–$0.895$ (five damped and two growing; the first seven rows, unchanged), three of the
nucleonic and one of the hyperonic star of $1.8\,M_\odot$ (rows 8 to 11) and two of the APR4 star of Sec. IV A
at $\chi=0.60$ and $0.65$ (rows 12 and 13). Six rates with $|f|=308$–$2959\,\mathrm{Hz}$ differ by
$0.2$–$0.4\%$ and seven with $|f|=131$–$249\,\mathrm{Hz}$ by $1.0$–$2.0\%$, without a further
increase towards lower $|f|$. The largest difference is $2.0044\%$ (nucleonic RMF, $1.8\,M_\odot$,
$\Omega/\Omega_{\rm p} = 0.8187$); it is contained in the uncertainties of the energy-balance rates
(`data/table_A1.csv`, `data/table_comparison.csv`). The ratios of the first seven rows are given to four
decimals as in version 1.1.0; the six new rows are not rounded. In rows 8 to 10 (nucleonic RMF) the rate of the
pair of solutions is the rate of `data/table_A1.csv`; in row 11 (hyperonic RMF at $0.8208$) the energy-balance rate is
the rate of `data/table_A1.csv` (footnote c); in rows 12 and 13 (APR4, $\chi=0.60$ and $0.65$) the rate of the pair of
solutions is the rate of `data/table_comparison.csv`. The other rate of each of these six ratios is not listed
separately in this record. Thirteen rows.

| Column | Unit | Description |
| --- | --- | --- |
| `eos` | — | Equation of state (`SLy4`, `Nucleonic RMF`, `Hyperonic RMF`, or `APR4`, the smoothed APR4 star of Sec. IV A with baryon mass $2\,M_\odot$) |
| `M_nonrot_label_Msun` | $M_\odot$ | Nominal nonrotating mass label (`1.8` or `1.4`); `1.743` for the APR4 star (gravitational mass of the nonrotating star) |
| `Omega_over_Omega_p` | — | Dimensionless spin ratio $\Omega/\Omega_{\rm p}$ (matching `table_A1.csv`, or `table_comparison.csv` for the APR4 star) |
| `ell` | — | Angular index $\ell=m$ (`2`) |
| `branch` | — | Mode branch (`counter` or `co`) |
| `regime` | — | Stability regime (`damped` or `growing`) |
| `gamma_energy_balance_over_pair_of_solutions` | — | Ratio $\gamma_{\rm energy\,balance} / \gamma_{\rm pair}$ |
| `rel_diff_pct` | % | Relative difference $100\,(\gamma_{\rm energy\,balance}/\gamma_{\rm pair} - 1)$ |
| `abs_f_Hz` | Hz | Absolute value of the inertial-frame frequency $f$ of the mode (added in v1.2.0; equal to $\lvert f\rvert$ in `table_A1.csv` or `table_comparison.csv`) |

## `data/test_fixed_spacetime_grids.csv` *(added in v1.2.0)*

Frequencies of the counter-rotating $\ell=m=2$ and $\ell=m=3$ modes with a fixed spacetime
(Cowling approximation, Sec. IV B) at $\Omega/\Omega_{\rm p}=0.99$ on two grids and with three values of
the artificial dissipation, for four of the six sequences (SLy4 $1.8\,M_\odot$, SLy4 $1.4\,M_\odot$, nucleonic RMF
$1.4\,M_\odot$ and hyperonic RMF $1.4\,M_\odot$). It documents the sentence of Sec. IV B that the smallest
$\ell=m=2$ frequency with a fixed spacetime, $27.9\,\mathrm{Hz}$ (SLy4, $1.8\,M_\odot$), changes by
less than $0.1\,\mathrm{Hz}$ with the grid and with the artificial dissipation: on the grid $3120\times24$ it
is $27.9108\,\mathrm{Hz}$, on $3999\times32$ $27.9225\,\mathrm{Hz}$, and for the dissipation $0.5$, $1$ and $2$ times
the usual value $27.8934$, $27.9108$ and $27.9801\,\mathrm{Hz}$ (largest change $0.0693\,\mathrm{Hz}$). Eight rows. The two
other sequences of $1.8\,M_\odot$ (nucleonic and hyperonic RMF) are not part of this test. For the
$\ell=m=3$ modes of the two $1.4\,M_\odot$ RMF stars the test followed the neighboring (second) mode of
`data/fixed_spacetime_second_modes.csv`, $|f|=234.0$ and $216.9\,\mathrm{Hz}$ (in parentheses in Table IV), and not the
mode of Fig. 5 (`data/fixed_spacetime.csv`), which is marked in the column `fixed_spacetime_mode`. The frequencies on
the grid $3120\times24$ equal those of `data/fixed_spacetime.csv` and `data/fixed_spacetime_second_modes.csv` to
$2\times10^{-8}$ (relative) in seven rows; the $\ell=2$ frequency of the hyperonic RMF star of $1.4\,M_\odot$ is
$0.53\,\mathrm{Hz}$ ($0.12\%$) higher in this test than in `data/fixed_spacetime.csv`.

| Column | Unit | Description |
| --- | --- | --- |
| `eos` | — | Equation of state (`SLy4`, `Nucleonic RMF`, or `Hyperonic RMF`) |
| `M_nonrot_Msun` | $M_\odot$ | Nominal nonrotating mass label (`1.8` or `1.4`) |
| `Omega_over_Omega_p` | — | Dimensionless spin ratio $\Omega/\Omega_{\rm p}$ of the model at $0.99$ (matching `table_A1.csv`) |
| `ell` | — | Angular index $\ell=m$ (`2` or `3`) |
| `fixed_spacetime_mode` | — | `primary` (the mode of `data/fixed_spacetime.csv`) or `second` (the neighboring mode of `data/fixed_spacetime_second_modes.csv`) |
| `f_grid_3120x24_Hz` | Hz | Inertial-frame frequency on the grid of $3120$ radial and $24$ angular points (the grid of `data/fixed_spacetime.csv`), usual dissipation |
| `f_grid_3999x32_Hz` | Hz | Frequency on the grid of $3999\times32$ points, usual dissipation |
| `f_dissipation_0p5_Hz` | Hz | Frequency on the grid $3120\times24$ with $0.5$ times the usual artificial dissipation |
| `f_dissipation_1p0_Hz` | Hz | Frequency on the grid $3120\times24$ with the usual dissipation (equal to `f_grid_3120x24_Hz`) |
| `f_dissipation_2p0_Hz` | Hz | Frequency on the grid $3120\times24$ with $2$ times the usual dissipation |

## `data/test_far_zone.csv` *(added in v1.1.0)*

Far-zone gravitational-wave power check for the SLy4 $1.4\,M_\odot$ star at
$\Omega/\Omega_{\rm p} = 0.903$ (complex scaling starting at $400\,r_{\rm e}$,
outer grid edge at $2200\,r_{\rm e}$), reported in Sec. II F. Here and in the
column names `r_min_R_e` and `r_max_R_e`, distances in equatorial radii are
measured in units of the **equatorial coordinate radius** $r_{\rm e}$ in the
radial coordinate $r$ of Krüger and Kokkotas (2020) (Sec. II D of the paper),
distinct from the equatorial circumferential radius `R_e_km` in
`data/table_A1.csv`. Three rows.

| Column | Unit | Description |
| --- | --- | --- |
| `eos` | — | Equation of state (`SLy4`) |
| `M_nonrot_label_Msun` | $M_\odot$ | Nominal nonrotating mass label (`1.4`) |
| `Omega_over_Omega_p` | — | Dimensionless spin ratio $\Omega/\Omega_{\rm p}$ (matching `table_A1.csv`) |
| `r_min_R_e` | $r_{\rm e}$ | Inner radius of the far-zone extraction interval, in equatorial coordinate radii |
| `r_max_R_e` | $r_{\rm e}$ | Outer radius of the far-zone extraction interval, in equatorial coordinate radii |
| `P_far_over_P_near` | — | Far-zone wave power divided by the power extracted near the star ($10$–$25\,r_{\rm e}$) |
| `rel_diff_pct` | % | Relative difference $100\,(P_{\rm far}/P_{\rm near} - 1)$ |

## `data/eos/*.csv`

Piecewise-polytropic parameters with a continuous speed of sound (O'Boyle
*et al.*, 2020) for the two RMF equations of state (Sec. II A; SLy4 uses the
published parameters of O'Boyle *et al.*, 2020, with nonrotating
$M_{\max} = 2.04\,M_\odot$) and for the smoothed APR4 comparison star
(Sec. IV A and Table III):

- `data/eos/nucleonic_rmf.csv` (10 segments, nucleonic RMF EOS, nonrotating
  $M_{\max} = 2.11\,M_\odot$)
- `data/eos/hyperonic_rmf.csv` (12 segments, hyperonic RMF EOS, nonrotating
  $M_{\max} = 2.03\,M_\odot$)
- `data/eos/apr4_comparison.csv` (7 segments, smoothed APR4 EOS joining the
  four polytropic pieces with three smooth transitions and three adjusted
  parameters to match the nonrotating $M_{\rm b} = 2\,M_\odot$ star of Gao and
  Shibata — $M = 1.743\,M_\odot$, $R = 11.11\,\mathrm{km}$, $\tau = 0.136\,\mathrm{s}$
  — and their spin frequency of $1165.9\,\mathrm{Hz}$ at $\chi = 0.57$; the
  comparison sequence itself is in `data/table_comparison.csv`)

Columns of the three segment tables (`nucleonic_rmf.csv`, `hyperonic_rmf.csv`,
`apr4_comparison.csv`; full thermodynamic formulas, including the logarithm of
the dimensionless specific enthalpy $h(\rho) = \ln[(\epsilon + p)/(\rho c^2)]$,
appear in the leading `#` comment headers):

| Column | Unit | Description |
| --- | --- | --- |
| `segment` | — | Integer segment index starting at 1 |
| `rho_min_g_cm3` | $\mathrm{g\,cm^{-3}}$ | Lower rest-mass density bound of the segment |
| `rho_max_g_cm3` | $\mathrm{g\,cm^{-3}}$ | Upper rest-mass density bound of the segment (`inf` on the final segment, denoting no upper bound) |
| `K` | $(\mathrm{g\,cm^{-3}})^{1-\Gamma}$ | Polytropic coefficient in mass-density units $p/c^2 = K\rho^\Gamma + \Lambda$ |
| `Gamma` | — | Dimensionless adiabatic index $\Gamma$ |
| `a` | — | Dimensionless energy-density integration constant |
| `Lambda_g_cm3` | $\mathrm{g\,cm^{-3}}$ | Pressure offset $\Lambda = p_{\rm offset}/c^2$ ($c^2\Lambda$ in $\mathrm{dyn\,cm^{-2}}$) |

### `data/eos/apr4_adjusted_parameters.csv` *(added in v1.1.0)*

The three adjusted parameters of the smoothed APR4 equation of state (Sec. IV A
and Table III) listed beside the published piecewise-polytropic APR4 values of
Read *et al.* (Phys. Rev. D **79**, 124032, 2009): the crust polytropic
constant $K_0$, the base-10 logarithm of the **unsmoothed** pressure parameter
$\log_{10}(p_1/\mathrm{dyn\,cm^{-2}})$ at the first core dividing density
$\rho_1 = 10^{14.7}\,\mathrm{g\,cm^{-3}}$ (before the smoothing: extending
segment 3 to $\rho_1$ gives $p_1 = 1.62865 \times 10^{34}\,\mathrm{dyn\,cm^{-2}}$,
whereas the smoothed EOS in `data/eos/apr4_comparison.csv` uses smooth-transition
segment 4 at $\rho_1$ and gives $1.72596 \times 10^{34}\,\mathrm{dyn\,cm^{-2}}$),
and the adiabatic exponent $\Gamma_2$ of the second core polytropic piece
(whose surviving unsmoothed part between the two smooth transitions around
$\rho_1$ and $\rho_2$ is segment 5). All other APR4 parameters
($\Gamma_0 = 1.35692$, $\Gamma_1 = 2.830$, $\Gamma_3 = 3.348$,
$\rho_1 = 10^{14.7}\,\mathrm{g\,cm^{-3}}$,
$\rho_2 = 10^{15.0}\,\mathrm{g\,cm^{-3}}$) are kept at their published values;
the resulting 7-segment smoothed EOS is given in `data/eos/apr4_comparison.csv`.
Three rows (after leading `#` comment lines).

| Column | Unit | Description |
| --- | --- | --- |
| `parameter` | — | Parameter symbol (`K_0`, `log10_p_1`, or `Gamma_2`) |
| `description` | — | Physical meaning and corresponding segment in `data/eos/apr4_comparison.csv` |
| `unit` | — | Physical unit of `published_value` and `adjusted_value` (`(g cm^-3)^(1 - Gamma_0)`, `log10(dyn cm^-2)`, or `dimensionless`) |
| `published_value` | per `unit` | Published piecewise-polytropic APR4 value from Read *et al.* (2009) |
| `adjusted_value` | per `unit` | Adjusted value used in `data/eos/apr4_comparison.csv` |
| `published_source` | — | Bibliographic source for `published_value` (`Read et al. (2009) Phys. Rev. D 79 124032`) |

## `data/simulations_3d/`

Two small files copied unchanged from the open 3D nonlinear simulation record
(P. Thakur, Zenodo, `https://doi.org/10.5281/zenodo.24768688`) to reproduce
Figure A1 for the SLy4 $1.8\,M_\odot$ star at $\Omega/\Omega_{\rm p} = 0.895$.
Geometric units use $G = c = M_\odot = 1$
($1\,M_\odot = 4.925490947 \times 10^{-3}\,\mathrm{ms} = 1.476625038\,\mathrm{km}$).

### `data/simulations_3d/FREQUENCY_TABLE.csv`

Matrix-pencil frequency measurements of the co-rotating $\ell=m=2$ $f$-mode at
three finite grid spacings (`0.16`, `0.125`, `0.1` $M_\odot$) and three
Richardson extrapolations to zero spacing (`order 1.301` fitted to the three
means; `order 1` and `order 2` from the two finest grids for comparison). Six
rows, thirteen columns. On the three zero-spacing extrapolation rows (rows 4–6,
CSV lines 5–7), the 15 empty cells across `f_rho22_r4_Hz`, `f_rho22_r7_Hz`,
`f_psi4_22_r60_Hz`, `f_psi4_22_r90_Hz`, and `spread_four_signals_Hz` are blank
because individual-signal frequencies and their four-signal spread are
inapplicable at zero grid spacing (Richardson extrapolation acts on the
four-signal means in `f_simulation_Hz`).

| Column | Unit | Description |
| --- | --- | --- |
| `row` | — | Row label (`grid spacing 0.16 Msun`, `grid spacing 0.125 Msun`, `grid spacing 0.1 Msun`, `zero spacing, order 1.301`, `zero spacing, order 1`, or `zero spacing, order 2`) |
| `grid_spacing_Msun` | $M_\odot$ | Finest-level 3D Cartesian grid spacing inside the star in solar geometric units (`0` on the three zero-spacing extrapolation rows) |
| `grid_spacing_km` | km | Same grid spacing in km (`grid_spacing_Msun` $\times 1.476625038$; `0` on the three zero-spacing extrapolation rows) |
| `f_rho22_r4_Hz` | Hz | Absolute co-rotating $\ell=m=2$ frequency $\lvert f\rvert$ from the $m=2$ rest-mass density oscillation at radius $r = 4\,M_\odot \approx 5.9\,\mathrm{km}$ (blank on rows 4–6: inapplicable at zero spacing) |
| `f_rho22_r7_Hz` | Hz | Absolute co-rotating $\ell=m=2$ frequency $\lvert f\rvert$ from the $m=2$ rest-mass density oscillation at radius $r = 7\,M_\odot \approx 10.3\,\mathrm{km}$ (blank on rows 4–6: inapplicable at zero spacing) |
| `f_psi4_22_r60_Hz` | Hz | Absolute co-rotating $\ell=m=2$ frequency $\lvert f\rvert$ from the $\ell=m=2$ Weyl scalar $\Psi_4^{22}$ at radius $r = 60\,M_\odot \approx 89\,\mathrm{km}$ (blank on rows 4–6: inapplicable at zero spacing) |
| `f_psi4_22_r90_Hz` | Hz | Absolute co-rotating $\ell=m=2$ frequency $\lvert f\rvert$ from the $\ell=m=2$ Weyl scalar $\Psi_4^{22}$ at radius $r = 90\,M_\odot \approx 133\,\mathrm{km}$ (blank on rows 4–6: inapplicable at zero spacing) |
| `f_simulation_Hz` | Hz | Mean of the four signal frequencies on finite-resolution rows 1–3, or Richardson-extrapolated frequency $\lvert f_0\rvert$ at zero spacing on rows 4–6 |
| `spread_four_signals_Hz` | Hz | Range (largest minus smallest) of the four signal frequencies on finite-resolution rows 1–3 (blank on rows 4–6: inapplicable at zero spacing) |
| `f_linear_Hz` | Hz | Reference absolute co-rotating $\ell=m=2$ frequency $\lvert f\rvert = 2993.320574\,\mathrm{Hz}$ from our linear full-GR calculation (`data/table_A1.csv`) |
| `uncertainty_linear_Hz` | Hz | Numerical uncertainty of our linear frequency (`0.019250\,\mathrm{Hz}`, matching `data/frequency_uncertainties.csv`) |
| `difference_percent` | % | Relative difference $100\,(f_{\rm simulation}/f_{\rm linear} - 1)$ |
| `note` | — | Text note describing the averaging or Richardson-extrapolation definition on each row |

### `data/simulations_3d/m2_signals_dx0.100.csv`

Time series of the four extracted $m=2$ oscillation signals at the finest 3D
grid spacing (`0.1` $M_\odot \approx 0.148\,\mathrm{km}$), in solar geometric
units ($G = c = M_\odot = 1$; $1\,M_\odot = 4.925490947 \times 10^{-3}\,\mathrm{ms} = 1.476625038\,\mathrm{km}$).
Five hundred and forty-four rows ($t = 0$ to $608.16\,M_\odot$ with
$\Delta t = 1.12\,M_\odot$), nine columns, no blank cells. The density signals
`rho22_r{4,7}_{re,im}` are the real and imaginary parts of the $\ell=m=2$
spherical-harmonic projection of the rest-mass density oscillation at extraction
radii $r = 4$ and $7\,M_\odot$ ($5.9$ and $10.3\,\mathrm{km}$) inside the star,
using the normalization of the upstream 3D simulation record
(`10.5281/zenodo.24768688`; overall amplitude cancels in the frequency fit). The
wave signals `psi4_22_r{60,90}_{re,im}` are the real and imaginary parts of the
unrescaled spin-weighted ($s=-2$) $\ell=m=2$ Weyl-scalar component $\Psi_4^{22}$
(not multiplied by $r$) at extraction radii $r = 60$ and $90\,M_\odot$ ($89$ and
$133\,\mathrm{km}$) outside the star. Figure A1 plots `psi4_22_r60_re` scaled by
$10^{-6}\,M_\odot^{-2}$ against retarded time $t - r$ in ms for $t - r > 0$.

| Column | Unit | Description |
| --- | --- | --- |
| `t_Msun` | $M_\odot$ | Coordinate simulation time $t$ in solar geometric units ($1\,M_\odot = 4.925490947 \times 10^{-3}\,\mathrm{ms}$) |
| `rho22_r4_re` | $M_\odot^{-2}$ | Real part of the $\ell=m=2$ rest-mass density mode at coordinate radius $r = 4\,M_\odot \approx 5.9\,\mathrm{km}$ (normalization as in upstream record `10.5281/zenodo.24768688`) |
| `rho22_r4_im` | $M_\odot^{-2}$ | Imaginary part of the $\ell=m=2$ rest-mass density mode at $r = 4\,M_\odot \approx 5.9\,\mathrm{km}$ |
| `rho22_r7_re` | $M_\odot^{-2}$ | Real part of the $\ell=m=2$ rest-mass density mode at coordinate radius $r = 7\,M_\odot \approx 10.3\,\mathrm{km}$ |
| `rho22_r7_im` | $M_\odot^{-2}$ | Imaginary part of the $\ell=m=2$ rest-mass density mode at $r = 7\,M_\odot \approx 10.3\,\mathrm{km}$ |
| `psi4_22_r60_re` | $M_\odot^{-2}$ | Real part of the unrescaled $\ell=m=2$ Weyl-scalar gravitational-wave mode $\Psi_4^{22}$ at $r = 60\,M_\odot \approx 89\,\mathrm{km}$ |
| `psi4_22_r60_im` | $M_\odot^{-2}$ | Imaginary part of $\Psi_4^{22}$ at $r = 60\,M_\odot \approx 89\,\mathrm{km}$ |
| `psi4_22_r90_re` | $M_\odot^{-2}$ | Real part of the unrescaled $\ell=m=2$ Weyl-scalar mode $\Psi_4^{22}$ at $r = 90\,M_\odot \approx 133\,\mathrm{km}$ |
| `psi4_22_r90_im` | $M_\odot^{-2}$ | Imaginary part of $\Psi_4^{22}$ at $r = 90\,M_\odot \approx 133\,\mathrm{km}$ |

## `reference/figure_data/*.csv` (and `output/figures/figure*_data.csv`)

When `reproduction` runs, `reproduction/figures.py` writes six figure-data CSVs
into `output/figures/` that are compared numerically against the golden files
in `reference/figure_data/` (while PDF verification checks `%PDF-` headers and
minimum file sizes). Sampled PCHIP and cubic-spline guide curves drawn between
symbols in Figures 1, 4, and 5 are not exported to the CSVs.

### `reference/figure_data/figure1_data.csv` (48 rows)

Plotted points and onset line positions for Figure 1 (omitting the sampled PCHIP
guide curves).

| Column | Unit | Description |
| --- | --- | --- |
| `eos` | — | Equation of state (`SLy4`, `Nucleonic RMF`, or `Hyperonic RMF`) |
| `M_nonrot_Msun` | $M_\odot$ | Nominal nonrotating mass label (`1.8` or `1.4`) |
| `Omega_over_Omega_p` | — | Dimensionless spin ratio $\Omega/\Omega_{\rm p}$ |
| `f_l2_counter_Hz` | Hz | Signed inertial-frame frequency $f$ of counter-rotating $\ell=m=2$ $f$-mode |
| `rate_per_s` | $\mathrm{s}^{-1}$ | **Absolute** damping or growth rate $\lvert\gamma\rvert = 1/\tau > 0$ (sign/stability is carried by `regime`) |
| `regime` | — | Stability regime (`damped` for $\gamma < 0$, `growing` for $\gamma > 0$) |
| `Omega_over_Omega_p_onset` | — | Vertical onset line position $(\Omega/\Omega_{\rm p})_{\rm on}$ for the sequence |

### `reference/figure_data/figure2_data.csv` (18 rows)

Plotted points, published-formula crosses, and $\lvert f\rvert^5$ scaling line
for Figure 2 (all 18 growing $\ell=m=2$ models).

| Column | Unit | Description |
| --- | --- | --- |
| `eos` | — | Equation of state (`SLy4`, `Nucleonic RMF`, or `Hyperonic RMF`) |
| `M_nonrot_Msun` | $M_\odot$ | Nominal nonrotating mass label (`1.8` or `1.4`) |
| `Omega_over_Omega_p` | — | Dimensionless spin ratio $\Omega/\Omega_{\rm p}$ |
| `abs_f_Hz` | Hz | Gravitational-wave frequency $\lvert f\rvert > 0$ |
| `growth_rate_fullgr_per_s` | $\mathrm{s}^{-1}$ | Positive full-GR growth rate $\gamma = 1/\tau > 0$ |
| `growth_rate_dk_per_s` | $\mathrm{s}^{-1}$ | Positive growth rate from the published Cowling fit of Doneva and Kokkotas (2015, Eq. (8), Table III) evaluated at our $M$, $I$, and $\lvert f\rvert$ |
| `growth_rate_f5_line_per_s` | $\mathrm{s}^{-1}$ | Scaling-line value $K_{\rm median}\,\lvert f\rvert^5$ |
| `K_median_per_s_Hz5` | $\mathrm{s}^{-1}\,\mathrm{Hz}^{-5}$ | Median scaling coefficient $K_{\rm median} = \mathrm{median}(\gamma/\lvert f\rvert^5) = 3.75212219973 \times 10^{-16}\,\mathrm{s}^{-1}\,\mathrm{Hz}^{-5}$ over the 18 growing models |

### `reference/figure_data/figure3_data.csv` (48 rows)

Plotted quadrupole-to-full-GR ratios for all three panels of Figure 3.

| Column | Unit | Description |
| --- | --- | --- |
| `eos` | — | Equation of state (`SLy4`, `Nucleonic RMF`, or `Hyperonic RMF`) |
| `M_nonrot_Msun` | $M_\odot$ | Nominal nonrotating mass label (`1.8` or `1.4`) |
| `Omega_over_Omega_p` | — | Dimensionless spin ratio $\Omega/\Omega_{\rm p}$ |
| `regime` | — | Stability regime (`damped` or `growing`) |
| `P_quad_over_P_full` | — | Ratio of quadrupole radiated power to full-GR radiated power (left panel) |
| `E_quad_over_E_full` | — | Ratio of quadrupole mode energy to full-GR mode energy (middle panel) |
| `gamma_quad_over_gamma_full` | — | Ratio of quadrupole rate to full-GR rate (right panel) |

### `reference/figure_data/figure4_data.csv` (42 rows)

Plotted growing modes for Figure 4 (24 growing $\ell=m=3$ models and 18 growing
$\ell=m=2$ models; sampled PCHIP guide curves are omitted from the CSV).

| Column | Unit | Description |
| --- | --- | --- |
| `eos` | — | Equation of state (`SLy4`, `Nucleonic RMF`, or `Hyperonic RMF`) |
| `M_nonrot_Msun` | $M_\odot$ | Nominal nonrotating mass label (`1.8` or `1.4`) |
| `ell` | — | Angular index $\ell = m$ (`3` or `2`) |
| `Omega_over_Omega_p` | — | Dimensionless spin ratio $\Omega/\Omega_{\rm p}$ |
| `f_Hz` | Hz | Signed inertial-frame frequency $f < 0$ |
| `growth_rate_per_s` | $\mathrm{s}^{-1}$ | Positive full-GR growth rate $\gamma = 1/\tau > 0$ |

### `reference/figure_data/figure5_data.csv` (96 rows)

Plotted frequencies in kHz for Figure 5 (48 $\ell=m=2$ models in panel (a) and
48 $\ell=m=3$ models in panel (b); sampled cubic-spline guide curves are
omitted from the CSV).

| Column | Unit | Description |
| --- | --- | --- |
| `eos` | — | Equation of state (`SLy4`, `Nucleonic RMF`, or `Hyperonic RMF`) |
| `M_nonrot_Msun` | $M_\odot$ | Nominal nonrotating mass label (`1.8` or `1.4`) |
| `ell` | — | Angular index $\ell = m$ (`2` or `3`) |
| `Omega_over_Omega_p` | — | Dimensionless spin ratio $\Omega/\Omega_{\rm p}$ |
| `f_fullgr_kHz` | kHz | Signed inertial-frame frequency $f / 1000$ in full GR |
| `f_fixed_spacetime_kHz` | kHz | Signed inertial-frame frequency $f / 1000$ with a fixed spacetime (Cowling approximation) |

### `reference/figure_data/figureA1_data.csv` (495 rows)

Plotted points and error bars for the right panel (5 rows, CSV lines 2–6) and
scaled waveform samples for the left panel (490 rows, CSV lines 7–496) of
Figure A1. On the 490 left-panel rows (`panel = left`, CSV lines 7–496), both
`y_err_lo` and `y_err_hi` are blank because the time-series waveform has no
error bars.

| Column | Unit | Description |
| --- | --- | --- |
| `panel` | — | Panel identifier (`right` or `left`) |
| `series` | — | Series identifier: `3d_simulation`, `3d_extrapolation`, or `linear_calculation` on `right`; `psi4_22_r60_re_scaled` on `left` |
| `x` | km (`right`) or ms (`left`) | Grid spacing $h$ in km on `right` (`0` for `3d_extrapolation` and `linear_calculation`); retarded time $t - r = (t_{M_\odot} - 60)\times 4.925490947 \times 10^{-3}\,\mathrm{ms}$ ($t - r > 0$) on `left` |
| `y` | Hz (`right`) or $10^{-6}\,M_\odot^{-2}$ (`left`) | Co-rotating $\ell=m=2$ frequency $\lvert f\rvert$ in Hz on `right`; scaled $\mathrm{Re}\,\Psi_4^{22}(r=60\,M_\odot) / 10^{-6}$ in $10^{-6}\,M_\odot^{-2}$ on `left` |
| `y_err_lo` | Hz (`right`) or — (`left`) | Lower error-bar length in Hz on `right` (half four-signal spread for `3d_simulation`, $f_0 - f_{\rm order\,2}$ for `3d_extrapolation`, `0` for `linear_calculation`); blank on `left` (CSV lines 7–496: waveform has no error bars) |
| `y_err_hi` | Hz (`right`) or — (`left`) | Upper error-bar length in Hz on `right` (half four-signal spread for `3d_simulation`, $f_{\rm order\,1} - f_0$ for `3d_extrapolation`, `0` for `linear_calculation`); blank on `left` (CSV lines 7–496: waveform has no error bars) |
