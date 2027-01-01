"""Integrity, numerical, table-cell, and figure-data verification against reference/."""
from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path

import numpy as np

from .data import (
    DATA,
    EOS_ORDER,
    FIGURE_STEMS,
    REFERENCE,
    ROOT,
    SEQUENCE_ORDER,
    load_apr4_adjusted_parameters,
    load_comparison,
    load_fixed_spacetime,
    load_fixed_spacetime_l3,
    load_fixed_spacetime_published_formulas,
    load_fixed_spacetime_second_modes,
    load_formula_comparison_full_gr,
    load_frequency_uncertainties,
    load_l4,
    load_onset_scan_l2,
    load_onset_scan_l3,
    load_onset_scan_l4,
    load_onset_stars_l2,
    load_onset_t_over_w,
    load_onset_t_over_w_published_formula,
    load_sequences,
    load_table_a1,
    load_table_comparison_chi0p57,
    load_test_far_zone,
    load_test_fixed_spacetime_grids,
    load_tests_nonrotating_one_dimensional,
    load_tests_polytropes_fixed_spacetime,
    load_tests_polytropes_full_gr,
    load_tests_two_ways,
    read_csv_rows,
)
from .interp import cubic_spline_not_a_knot
from .tables import (
    TABLE_NAMES,
    _fmt_ratio_table4,
    _fmt_signed_math,
    _tau_parts_table2,
    parse_tex_cells,
)

# Sequence-free fit coefficients of Krueger (2026), arXiv:2612.28737, Eq. (12), Tables IX and X.
KRUEGER_2026_COEFFS: dict[tuple[int, str], tuple[tuple[float, float, float], ...]] = {
    (2, "counter"): (
        (-0.18565650, -0.26941069, -0.00888640),
        (0.86450691, 0.12453369, 0.00192312),
        (0.81539251, -0.05211920, 0.00055426),
    ),
    (2, "co"): (
        (-0.18565650, 0.00406335, -0.00004142),
        (0.86450691, 0.24059751, -0.00972375),
        (0.81539251, -0.06241172, 0.00438396),
    ),
    (3, "counter"): (
        (-0.32025973, -0.47317115, -0.01903111),
        (1.40395531, 0.15944656, 0.01004875),
        (0.95305102, -0.05113464, -0.00168122),
    ),
}


def eval_krueger_2026_hz(
    mass_msun: float,
    i_1e45_g_cm2: float,
    spin_frequency_hz: float,
    ell: int,
    branch: str,
) -> float:
    """Evaluate Krueger (2026), arXiv:2612.28737, Eq. (12) in Krueger's inertial-frame sign convention (Hz)."""
    eta = math.sqrt((mass_msun ** 3) / i_1e45_g_cm2)
    omega_hat = mass_msun * (2.0 * math.pi * spin_frequency_hz / 1000.0)
    c, d_coeff, e_coeff = KRUEGER_2026_COEFFS[(ell, branch)]
    sigma_hat = sum(
        (c[k] + d_coeff[k] * eta + e_coeff[k] * eta * eta) * (omega_hat ** k)
        for k in range(3)
    )
    return 1000.0 * sigma_hat / mass_msun


def eval_doneva_2013_l2_counter_hz(
    m_nonrot_msun: float,
    r_nonrot_km: float,
    spin_frequency_hz: float,
    nu_k_hz: float | None = None,
) -> float:
    """Evaluate Doneva et al. (2013, PRD 88, 044052, Eqs. 21, 25, 29) counter-rotating l=m=2 inertial frequency (Hz)."""
    mb = m_nonrot_msun / 1.4
    rb = r_nonrot_km / 10.0
    sqrt_term = math.sqrt(mb / (rb ** 3))
    f0 = 1000.0 * (1.562 + 1.151 * sqrt_term)
    nuk = 1000.0 * (1.716 * sqrt_term - 0.189) if nu_k_hz is None else nu_k_hz
    ratio = spin_frequency_hz / nuk
    f_rot = f0 * (1.0 + 0.402 * ratio - 0.406 * ratio * ratio)
    return f_rot - 2.0 * spin_frequency_hz


def eval_doneva_2015_l2_counter_hz(
    mass_msun: float,
    i_1e45_g_cm2: float,
    spin_frequency_hz: float,
) -> float:
    """Evaluate Doneva & Kokkotas (2015, PRD 92, 124004, Eq. 2, Table I) counter-rotating l=m=2 inertial frequency (Hz)."""
    eta = math.sqrt((mass_msun ** 3) / i_1e45_g_cm2)
    h = mass_msun * (2.0 * math.pi * spin_frequency_hz / 1000.0)
    a1, a2, a3 = -1.76, -0.143, -6.65e-3
    b1, b2, b3 = 3.64, -4.36e-2, 2.00e-3
    sig_m = (a1 + a2 * h + a3 * h * h) + (b1 + b2 * h + b3 * h * h) * eta
    return 1000.0 * sig_m / mass_msun


def eval_morsink_1999_onset_t_over_w(m_onset_msun: float, m_max_nonrot_msun: float) -> float:
    """Evaluate Morsink, Stergioulas, and Blattnig (1999, ApJ 510, 854) l=m=2 onset T/|W| formula."""
    return 0.115 - 0.048 * (m_onset_msun / m_max_nonrot_msun)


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


def _linear_zero_crossing(x: np.ndarray, f: np.ndarray) -> float:
    """Linearly interpolate x where monotonically decreasing f(x) crosses zero."""
    for i in range(len(x) - 1):
        if f[i] >= 0.0 and f[i + 1] <= 0.0:
            return float(x[i] - f[i] * (x[i + 1] - x[i]) / (f[i + 1] - f[i]))
    raise ValueError("No positive-to-negative zero crossing found for linear interpolation")


def _quadratic_zero_crossing(x: np.ndarray, f: np.ndarray) -> float:
    """Find the zero crossing of the quadratic polynomial passing through three points."""
    if len(x) != 3:
        raise ValueError(f"Expected 3 points for quadratic onset interpolation, got {len(x)}")
    coeffs = np.polyfit(x, f, 2)
    roots = [
        float(r.real)
        for r in np.roots(coeffs)
        if abs(r.imag) < 1e-11 and float(x.min()) <= float(r.real) <= float(x.max())
    ]
    if len(roots) != 1:
        raise ValueError(f"Expected one real root inside scan bracket, got {roots}")
    return roots[0]


def _cubic_onset_from_axis_ratio(
    ar: np.ndarray,
    xs: np.ndarray,
    nus: np.ndarray,
    fs: np.ndarray,
) -> tuple[float, float, float, float, float, float, float]:
    """Find l=m=2 onset and bracketing-line comparison via cubic polynomials in axis ratio."""
    if len(ar) != 4:
        raise ValueError(f"Expected 4 stars for cubic onset interpolation, got {len(ar)}")
    ar0 = float(np.mean(ar))
    u = ar - ar0
    pf = np.polyfit(u, fs, 3)
    roots = [
        float(r.real) + ar0
        for r in np.roots(pf)
        if abs(r.imag) < 1e-11 and float(ar.min()) <= float(r.real) + ar0 <= float(ar.max())
    ]
    if len(roots) != 1:
        raise ValueError(f"Expected one real cubic root inside axis-ratio bracket, got {roots}")
    ar_cub = roots[0]
    px = np.polyfit(u, xs, 3)
    pnu = np.polyfit(u, nus, 3)
    x_cub = float(np.polyval(px, ar_cub - ar0))
    nu_cub = float(np.polyval(pnu, ar_cub - ar0))

    idx = next(
        (i for i in range(len(fs) - 1) if fs[i] >= 0.0 and fs[i + 1] <= 0.0),
        None,
    )
    if idx is None:
        raise ValueError("No positive-to-negative zero crossing found in l=m=2 onset stars")
    t_lin = float(-fs[idx] / (fs[idx + 1] - fs[idx]))
    ar_lin = float(ar[idx] + t_lin * (ar[idx + 1] - ar[idx]))
    x_lin = float(np.polyval(px, ar_lin - ar0))
    nu_lin = float(np.polyval(pnu, ar_lin - ar0))
    dnu_dx = float(np.polyval(np.polyder(pnu), ar_cub - ar0)) / float(
        np.polyval(np.polyder(px), ar_cub - ar0)
    )
    return ar_cub, x_cub, nu_cub, ar_lin, x_lin, nu_lin, dnu_dx


def _spline_zero_crossing(x: np.ndarray, f: np.ndarray) -> float:
    """Find the zero crossing of the not-a-knot cubic spline passing through (x, f)."""
    idx = next(
        (i for i in range(len(x) - 1) if f[i] >= 0.0 and f[i + 1] <= 0.0),
        None,
    )
    if idx is None:
        raise ValueError("No positive-to-negative zero crossing found for cubic spline")
    lo, hi = float(x[idx]), float(x[idx + 1])
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        val = float(cubic_spline_not_a_knot(x, f, np.array([mid]))[0])
        if val > 0.0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def verify_supplementary_datasets() -> dict[str, int]:
    """Verify internal consistency of the onset, fixed-spacetime l=3, and test datasets (v1.1.0 and v1.2.0)."""
    seqs = load_sequences()
    a1_099 = {
        (r["eos"], float(r["M_nonrot_Msun"])): r
        for r in load_table_a1()
        if float(r["Omega_over_Omega_p"]) > 0.985
    }
    fs_099 = {
        (r["eos"], float(r["M_nonrot_Msun"])): r
        for r in load_fixed_spacetime()
        if float(r["Omega_over_Omega_p"]) > 0.985
    }

    tw = load_onset_t_over_w()
    if len(tw) != 6:
        raise ValueError(f"Expected 6 rows in onset_T_over_W.csv, got {len(tw)}")
    for r, (eos, m_lab) in zip(tw, SEQUENCE_ORDER):
        if (r["eos"], float(r["M_nonrot_label_Msun"])) != (eos, m_lab):
            raise ValueError(f"Sequence order mismatch in onset_T_over_W.csv: {r}")
        t2 = float(r["T_over_W_onset_l2"])
        t3 = float(r["T_over_W_onset_l3"])
        t99 = float(r["T_over_W_at_0p99"])
        if not (0.0 < t3 < t2 < t99 < 0.2):
            raise ValueError(f"Unexpected T/|W| ordering for {eos} {m_lab}: {t3}, {t2}, {t99}")

    fs_l3 = load_fixed_spacetime_l3()
    if len(fs_l3) != 6:
        raise ValueError(f"Expected 6 rows in fixed_spacetime_l3_onset_and_growth.csv, got {len(fs_l3)}")
    n_second_modes = 0
    for r, s, (eos, m_lab) in zip(fs_l3, seqs, SEQUENCE_ORDER):
        if (r["eos"], float(r["M_nonrot_label_Msun"])) != (eos, m_lab):
            raise ValueError(f"Sequence order mismatch in fixed_spacetime_l3_onset_and_growth.csv: {r}")
        if not math.isclose(
            float(r["Omega_over_Omega_p_onset_l3_full_GR"]),
            float(s["Omega_over_Omega_p_onset_l3"]),
            rel_tol=1e-12,
        ):
            raise ValueError(f"Full-GR l=3 onset mismatch for {eos} {m_lab}")
        if float(r["Omega_over_Omega_p_onset_l3_fixed_spacetime"]) <= float(
            r["Omega_over_Omega_p_onset_l3_full_GR"]
        ):
            raise ValueError(f"Expected fixed-spacetime l=3 onset above full GR for {eos} {m_lab}")
        a99 = a1_099[(eos, m_lab)]
        f99 = fs_099[(eos, m_lab)]
        tau_gr = float(r["tau_0p99_full_GR_s"])
        tau_fs = float(r["tau_0p99_fixed_spacetime_s"])
        if not math.isclose(tau_gr, 1.0 / float(a99["gamma_l3_counter_per_s"]), rel_tol=1e-12):
            raise ValueError(f"Full-GR l=3 tau mismatch vs table_A1.csv for {eos} {m_lab}")
        if not math.isclose(tau_fs, 1.0 / float(f99["gamma_l3_counter_multipole_per_s"]), rel_tol=1e-12):
            raise ValueError(f"Fixed-spacetime l=3 tau mismatch vs fixed_spacetime.csv for {eos} {m_lab}")
        if not math.isclose(float(r["tau_ratio_0p99_fixed_over_full_GR"]), tau_fs / tau_gr, rel_tol=1e-12):
            raise ValueError(f"Fixed/full-GR tau ratio mismatch for {eos} {m_lab}")
        if r["tau_0p99_fixed_spacetime_second_mode_s"]:
            n_second_modes += 1
            tau_fs2 = float(r["tau_0p99_fixed_spacetime_second_mode_s"])
            if not math.isclose(
                float(r["tau_ratio_0p99_second_mode_fixed_over_full_GR"]),
                tau_fs2 / tau_gr,
                rel_tol=1e-12,
            ):
                raise ValueError(f"Second-mode tau ratio mismatch for {eos} {m_lab}")
    if n_second_modes != 2:
        raise ValueError(f"Expected 2 second-mode rows in fixed_spacetime_l3_onset_and_growth.csv, got {n_second_modes}")

    poly_gr = load_tests_polytropes_full_gr()
    if len(poly_gr) != 24:
        raise ValueError(f"Expected 24 rows in tests_polytropes_full_GR.csv, got {len(poly_gr)}")
    for r in poly_gr:
        pub = float(r["f_published_Hz"])
        if not math.isclose(
            float(r["diff_grid_3120x50_Hz"]),
            float(r["f_ours_grid_3120x50_Hz"]) - pub,
            abs_tol=1e-6,
        ):
            raise ValueError(f"3120x50 difference mismatch in tests_polytropes_full_GR.csv: {r}")
        if not math.isclose(
            float(r["diff_finer_grids_Hz"]),
            float(r["f_ours_finer_grids_Hz"]) - pub,
            abs_tol=1e-6,
        ):
            raise ValueError(f"Finer-grid difference mismatch in tests_polytropes_full_GR.csv: {r}")

    poly_fs = load_tests_polytropes_fixed_spacetime()
    zink_rows = [r for r in poly_fs if r["test_group"] == "zink2010_polytropes"]
    nonrot_rows = [r for r in poly_fs if r["test_group"] == "nonrotating_1d_check"]
    if len(zink_rows) != 20 or len(nonrot_rows) != 12 or len(poly_fs) != 32:
        raise ValueError(
            f"Unexpected row counts in tests_polytropes_fixed_spacetime.csv: "
            f"{len(zink_rows)} zink, {len(nonrot_rows)} nonrotating"
        )
    for r in poly_fs:
        f_ref = float(r["f_rot_ref_Hz"])
        f_our = float(r["f_rot_ours_Hz"])
        rel = 100.0 * (f_our - f_ref) / f_ref
        if not math.isclose(float(r["rel_diff_pct"]), rel, rel_tol=1e-11, abs_tol=1e-12):
            raise ValueError(f"Relative difference mismatch in tests_polytropes_fixed_spacetime.csv: {r}")

    two_ways = load_tests_two_ways()
    if len(two_ways) != 13:
        raise ValueError(f"Expected 13 rows in tests_two_ways.csv, got {len(two_ways)}")
    for r in two_ways:
        rat = float(r["gamma_energy_balance_over_pair_of_solutions"])
        if not math.isclose(float(r["rel_diff_pct"]), 100.0 * (rat - 1.0), abs_tol=1e-6):
            raise ValueError(f"Relative difference mismatch in tests_two_ways.csv: {r}")

    far_zone = load_test_far_zone()
    if len(far_zone) != 3:
        raise ValueError(f"Expected 3 rows in test_far_zone.csv, got {len(far_zone)}")
    for r in far_zone:
        rat = float(r["P_far_over_P_near"])
        if not math.isclose(float(r["rel_diff_pct"]), 100.0 * (rat - 1.0), abs_tol=1e-6):
            raise ValueError(f"Relative difference mismatch in test_far_zone.csv: {r}")

    formula_cmp = load_formula_comparison_full_gr()
    if len(formula_cmp) != 126:
        raise ValueError(
            f"Expected 126 rows in formula_comparison_full_GR.csv, got {len(formula_cmp)}"
        )
    a1_rot = {
        (r["eos"], float(r["M_nonrot_Msun"]), round(float(r["Omega_over_Omega_p"]), 9)): r
        for r in load_table_a1()
        if float(r["spin_frequency_Hz"]) > 0.0
    }
    if len(a1_rot) != 42:
        raise ValueError(f"Expected 42 rotating models in table_A1.csv, got {len(a1_rot)}")
    f_col_map = {
        (2, "counter"): "f_l2_counter_Hz",
        (2, "co"): "f_l2_co_Hz",
        (3, "counter"): "f_l3_counter_Hz",
    }
    mode_diffs_hz: dict[tuple[int, str], list[float]] = {k: [] for k in f_col_map}
    mode_diffs_pct: dict[tuple[int, str], list[float]] = {k: [] for k in f_col_map}
    seen_formula_keys: set[tuple[str, float, float, int, str]] = set()
    for r in formula_cmp:
        ell = int(r["ell"])
        branch = r["branch"]
        mode = (ell, branch)
        if mode not in f_col_map:
            raise ValueError(f"Unexpected mode in formula_comparison_full_GR.csv: {mode}")
        m_key = (r["eos"], float(r["M_nonrot_label_Msun"]), round(float(r["Omega_over_Omega_p"]), 9))
        if m_key not in a1_rot:
            raise ValueError(f"Model in formula_comparison_full_GR.csv missing from table_A1.csv: {m_key}")
        row_key = (*m_key, ell, branch)
        if row_key in seen_formula_keys:
            raise ValueError(f"Duplicate row in formula_comparison_full_GR.csv: {row_key}")
        seen_formula_keys.add(row_key)
        a1_row = a1_rot[m_key]

        nu = float(r["spin_frequency_Hz"])
        if not math.isclose(nu, float(a1_row["spin_frequency_Hz"]), rel_tol=1e-12, abs_tol=1e-12):
            raise ValueError(f"Spin frequency mismatch vs table_A1.csv: {row_key}")
        f_in_ours = float(r["f_inertial_ours_Hz"])
        if not math.isclose(f_in_ours, float(a1_row[f_col_map[mode]]), rel_tol=1e-12, abs_tol=1e-12):
            raise ValueError(f"Inertial frequency mismatch vs table_A1.csv: {row_key}")

        sig_kr = eval_krueger_2026_hz(
            float(r["M_formula_Msun"]),
            float(r["I_formula_1e45_g_cm2"]),
            nu,
            ell,
            branch,
        )
        if branch == "counter":
            exp_f_in_formula = sig_kr
            exp_f_rot_ours = f_in_ours + ell * nu
            exp_f_rot_formula = sig_kr + ell * nu
        else:
            exp_f_in_formula = -sig_kr
            exp_f_rot_ours = -f_in_ours - ell * nu
            exp_f_rot_formula = sig_kr - ell * nu
        if not math.isclose(float(r["f_inertial_formula_Hz"]), exp_f_in_formula, rel_tol=1e-12, abs_tol=1e-11):
            raise ValueError(f"Formula inertial frequency mismatch: {row_key}")
        if not math.isclose(float(r["f_rot_ours_Hz"]), exp_f_rot_ours, rel_tol=1e-12, abs_tol=1e-11):
            raise ValueError(f"Rotating-frame frequency mismatch (ours): {row_key}")
        if not math.isclose(float(r["f_rot_formula_Hz"]), exp_f_rot_formula, rel_tol=1e-12, abs_tol=1e-11):
            raise ValueError(f"Rotating-frame frequency mismatch (formula): {row_key}")

        diff_hz = float(r["diff_Hz"])
        rel_pct = float(r["rel_diff_pct"])
        if not math.isclose(diff_hz, exp_f_rot_formula - exp_f_rot_ours, rel_tol=1e-12, abs_tol=1e-11):
            raise ValueError(f"diff_Hz mismatch in formula_comparison_full_GR.csv: {row_key}")
        if not math.isclose(rel_pct, 100.0 * diff_hz / exp_f_rot_ours, rel_tol=1e-12, abs_tol=1e-11):
            raise ValueError(f"rel_diff_pct mismatch in formula_comparison_full_GR.csv: {row_key}")
        mode_diffs_hz[mode].append(diff_hz)
        mode_diffs_pct[mode].append(rel_pct)

    expected_rms = {
        (2, "counter"): (20, 1.0),
        (2, "co"): (13, 2.5),
        (3, "counter"): (95, 4.1),
    }
    for mode, (exp_hz_int, exp_pct_1dp) in expected_rms.items():
        dhz = mode_diffs_hz[mode]
        dpct = mode_diffs_pct[mode]
        if len(dhz) != 42:
            raise ValueError(f"Expected 42 models for {mode} in formula_comparison_full_GR.csv, got {len(dhz)}")
        rms_hz = math.sqrt(sum(v * v for v in dhz) / len(dhz))
        rms_pct = math.sqrt(sum(v * v for v in dpct) / len(dpct))
        if round(rms_hz) != exp_hz_int or round(rms_pct, 1) != exp_pct_1dp:
            raise ValueError(
                f"Formula comparison RMS mismatch for {mode}: "
                f"got {rms_hz:.3f} Hz ({rms_pct:.3f}%), expected {exp_hz_int} Hz ({exp_pct_1dp}%)"
            )

    # Verify onset_stars_l2.csv (24 rows), onset_scan_l3.csv (18 rows),
    # onset_scan_l4.csv (9 rows), and onset_scan_l2.csv (22 rows for Fig. 1 curve)
    a1_all = load_table_a1()
    l4_rows, on4_rows = load_l4()
    seq_by_key = {(r["eos"], float(r["M_nonrot_label_Msun"])): r for r in seqs}
    on4_by_key = {(r["eos"], float(r["M_nonrot_Msun"])): r for r in on4_rows}
    a1_by_seq_x = {
        (r["eos"], float(r["M_nonrot_Msun"]), round(float(r["Omega_over_Omega_p"]), 9)): r
        for r in a1_all
    }
    grid_allowance_x = 0.00003

    fig2_growing = [r for r in a1_all if float(r["gamma_l2_counter_per_s"]) > 0.0]
    if len(fig2_growing) != 18:
        raise ValueError(f"Expected 18 growing l=m=2 models for Fig. 2, got {len(fig2_growing)}")
    for r in fig2_growing:
        if not r["I_1e45_g_cm2"].strip() or float(r["I_1e45_g_cm2"]) <= 0.0:
            raise ValueError(f"Missing or nonpositive I_1e45_g_cm2 for Fig. 2 model: {r}")

    stars_l2 = load_onset_stars_l2()
    if len(stars_l2) != 24:
        raise ValueError(f"Expected 24 rows in onset_stars_l2.csv, got {len(stars_l2)}")
    for idx_seq, (eos, m_lab) in enumerate(SEQUENCE_ORDER):
        pts = stars_l2[4 * idx_seq : 4 * (idx_seq + 1)]
        if any((p["eos"], float(p["M_nonrot_Msun"])) != (eos, m_lab) for p in pts):
            raise ValueError(f"Sequence order mismatch in onset_stars_l2.csv for {eos} {m_lab}")
        for p in pts:
            if p["use"] not in ("star calculated for the onset", "model of Table A1"):
                raise ValueError(f"Unexpected 'use' label in onset_stars_l2.csv: {p['use']!r}")
            if p["use"] == "model of Table A1":
                akey = (eos, m_lab, round(float(p["Omega_over_Omega_p"]), 9))
                if akey not in a1_by_seq_x:
                    raise ValueError(f"Table A1 model in onset_stars_l2.csv missing from table_A1.csv: {akey}")
                arow = a1_by_seq_x[akey]
                if not (
                    math.isclose(float(p["Omega_over_Omega_p"]), float(arow["Omega_over_Omega_p"]), rel_tol=1e-12)
                    and math.isclose(float(p["spin_frequency_Hz"]), float(arow["spin_frequency_Hz"]), rel_tol=1e-12)
                    and math.isclose(float(p["f_l2_counter_Hz"]), float(arow["f_l2_counter_Hz"]), rel_tol=1e-12)
                ):
                    raise ValueError(f"Table A1 row mismatch in onset_stars_l2.csv: {akey}")
        ar = np.array([float(p["axis_ratio"]) for p in pts], dtype=float)
        xs = np.array([float(p["Omega_over_Omega_p"]) for p in pts], dtype=float)
        nus = np.array([float(p["spin_frequency_Hz"]) for p in pts], dtype=float)
        fs = np.array([float(p["f_l2_counter_Hz"]) for p in pts], dtype=float)
        if not (np.all(np.diff(xs) > 0.0) and np.all(np.diff(ar) < 0.0)):
            raise ValueError(f"Non-monotonic spin or axis ratio in onset_stars_l2.csv for {eos} {m_lab}")
        _, x_cub, nu_cub, _, x_lin, nu_lin, dnu_dx = _cubic_onset_from_axis_ratio(ar, xs, nus, fs)
        sref = seq_by_key[(eos, m_lab)]
        x_ref = float(sref["Omega_over_Omega_p_onset_l2"])
        nu_ref = float(sref["nu_onset_l2_Hz"])
        u_ref = float(sref["uncertainty_Omega_over_Omega_p_onset_l2"])
        if abs(x_cub - x_ref) > 0.00003:
            raise ValueError(f"l=2 cubic onset x mismatch for {eos} {m_lab}: {x_cub} vs {x_ref}")
        if abs(nu_cub - nu_ref) > 0.02:
            raise ValueError(f"l=2 cubic onset nu mismatch for {eos} {m_lab}: {nu_cub} vs {nu_ref}")
        u_calc = abs(x_lin - x_cub) + grid_allowance_x
        if abs(u_calc - u_ref) > 0.00003:
            raise ValueError(f"l=2 onset uncertainty mismatch for {eos} {m_lab}: {u_calc} vs {u_ref}")
        if u_calc >= 0.0005 or u_ref >= 0.0005:
            raise ValueError(f"l=2 onset uncertainty >= 0.0005 for {eos} {m_lab}: {u_calc}, {u_ref}")
        dnu_lin = abs(nu_lin - nu_cub)
        u_nu = dnu_lin + grid_allowance_x * abs(dnu_dx)
        if dnu_lin >= 0.2 or u_nu >= 0.2:
            raise ValueError(f"l=2 onset spin-frequency uncertainty >= 0.2 Hz for {eos} {m_lab}: {dnu_lin}, {u_nu}")

    scan_l3 = load_onset_scan_l3()
    if len(scan_l3) != 18:
        raise ValueError(f"Expected 18 rows in onset_scan_l3.csv, got {len(scan_l3)}")
    for idx_seq, (eos, m_lab) in enumerate(SEQUENCE_ORDER):
        pts = scan_l3[3 * idx_seq : 3 * (idx_seq + 1)]
        if any((p["eos"], float(p["M_nonrot_Msun"])) != (eos, m_lab) for p in pts):
            raise ValueError(f"Sequence order mismatch in onset_scan_l3.csv for {eos} {m_lab}")
        xs = np.array([float(p["Omega_over_Omega_p"]) for p in pts], dtype=float)
        nus = np.array([float(p["spin_frequency_Hz"]) for p in pts], dtype=float)
        fs = np.array([float(p["f_l3_counter_Hz"]) for p in pts], dtype=float)
        if not np.all(np.diff(xs) > 0.0):
            raise ValueError(f"Non-increasing Omega/Omega_p in onset_scan_l3.csv for {eos} {m_lab}")
        sref = seq_by_key[(eos, m_lab)]
        x_ref = float(sref["Omega_over_Omega_p_onset_l3"])
        nu_ref = float(sref["nu_onset_l3_Hz"])
        u_ref = float(sref["uncertainty_Omega_over_Omega_p_onset_l3"])
        pnu = np.polyfit(xs, nus, 2)
        x_quad = _quadratic_zero_crossing(xs, fs)
        nu_quad = float(np.polyval(pnu, x_quad))
        x_lin = _linear_zero_crossing(xs, fs)
        nu_lin = _linear_zero_crossing(nus, fs)
        nu_lin_quad = float(np.polyval(pnu, x_lin))
        dnu_dx = float(np.polyval(np.polyder(pnu), x_quad))
        if not math.isclose(x_quad, x_ref, rel_tol=1e-12, abs_tol=1e-12):
            raise ValueError(f"l=3 quadratic onset x mismatch for {eos} {m_lab}: {x_quad} vs {x_ref}")
        if not math.isclose(nu_quad, nu_ref, rel_tol=1e-12, abs_tol=1e-10):
            raise ValueError(f"l=3 quadratic onset nu mismatch for {eos} {m_lab}: {nu_quad} vs {nu_ref}")
        u_calc = abs(x_lin - x_quad) + grid_allowance_x
        if not math.isclose(u_calc, u_ref, rel_tol=1e-12, abs_tol=1e-12):
            raise ValueError(f"l=3 onset uncertainty mismatch for {eos} {m_lab}: {u_calc} vs {u_ref}")
        if u_calc >= 0.0005 or abs(nu_lin - nu_quad) >= 0.2 or (abs(nu_lin_quad - nu_quad) + grid_allowance_x * abs(dnu_dx)) >= 0.2:
            raise ValueError(f"l=3 linear-quadratic onset uncertainty exceeds paper bound for {eos} {m_lab}")
        a1_sub = [r for r in a1_all if r["eos"] == eos and float(r["M_nonrot_Msun"]) == m_lab]
        comb = {
            float(r["Omega_over_Omega_p"]): (float(r["spin_frequency_Hz"]), float(r["f_l3_counter_Hz"]))
            for r in a1_sub
        }
        for xi, nui, fi in zip(xs, nus, fs):
            comb[float(xi)] = (float(nui), float(fi))
        cx = np.array(sorted(comb), dtype=float)
        cnu = np.array([comb[k][0] for k in cx], dtype=float)
        cf = np.array([comb[k][1] for k in cx], dtype=float)
        x_cs = _spline_zero_crossing(cx, cf)
        nu_cs = float(cubic_spline_not_a_knot(cx, cnu, np.array([x_cs]))[0])
        if abs(x_cs - x_ref) >= 0.0005 or abs(nu_cs - nu_ref) >= 0.2:
            raise ValueError(f"l=3 cubic-spline onset exceeds paper uncertainty for {eos} {m_lab}")

    scan_l4 = load_onset_scan_l4()
    if len(scan_l4) != 9:
        raise ValueError(f"Expected 9 rows in onset_scan_l4.csv, got {len(scan_l4)}")
    for idx_seq, eos in enumerate(EOS_ORDER):
        m_lab = 1.4
        pts = scan_l4[3 * idx_seq : 3 * (idx_seq + 1)]
        if any((p["eos"], float(p["M_nonrot_Msun"])) != (eos, m_lab) for p in pts):
            raise ValueError(f"Sequence order mismatch in onset_scan_l4.csv for {eos} {m_lab}")
        xs = np.array([float(p["Omega_over_Omega_p"]) for p in pts], dtype=float)
        nus = np.array([float(p["spin_frequency_Hz"]) for p in pts], dtype=float)
        fs = np.array([float(p["f_l4_counter_Hz"]) for p in pts], dtype=float)
        if not np.all(np.diff(xs) > 0.0):
            raise ValueError(f"Non-increasing Omega/Omega_p in onset_scan_l4.csv for {eos} {m_lab}")
        oref = on4_by_key[(eos, m_lab)]
        x_ref = float(oref["Omega_over_Omega_p_onset"])
        nu_ref = float(oref["spin_frequency_onset_Hz"])
        u_ref = float(oref["uncertainty_Omega_over_Omega_p"])
        pnu = np.polyfit(xs, nus, 2)
        x_quad = _quadratic_zero_crossing(xs, fs)
        nu_quad = float(np.polyval(pnu, x_quad))
        x_lin = _linear_zero_crossing(xs, fs)
        nu_lin = _linear_zero_crossing(nus, fs)
        nu_lin_quad = float(np.polyval(pnu, x_lin))
        dnu_dx = float(np.polyval(np.polyder(pnu), x_quad))
        if not math.isclose(x_quad, x_ref, rel_tol=1e-12, abs_tol=1e-12):
            raise ValueError(f"l=4 quadratic onset x mismatch for {eos} {m_lab}: {x_quad} vs {x_ref}")
        if not math.isclose(nu_quad, nu_ref, rel_tol=1e-12, abs_tol=1e-10):
            raise ValueError(f"l=4 quadratic onset nu mismatch for {eos} {m_lab}: {nu_quad} vs {nu_ref}")
        u_calc = abs(x_lin - x_quad) + grid_allowance_x
        if not math.isclose(u_calc, u_ref, rel_tol=1e-12, abs_tol=1e-12):
            raise ValueError(f"l=4 onset uncertainty mismatch for {eos} {m_lab}: {u_calc} vs {u_ref}")
        if u_calc >= 0.0005 or abs(nu_lin - nu_quad) >= 0.2 or (abs(nu_lin_quad - nu_quad) + grid_allowance_x * abs(dnu_dx)) >= 0.2:
            raise ValueError(f"l=4 linear-quadratic onset uncertainty exceeds paper bound for {eos} {m_lab}")
        l4_sub = [r for r in l4_rows if r["eos"] == eos and float(r["M_nonrot_Msun"]) == m_lab]
        comb = {
            float(r["Omega_over_Omega_p"]): (float(r["spin_frequency_Hz"]), float(r["f_l4_counter_Hz"]))
            for r in l4_sub
        }
        for xi, nui, fi in zip(xs, nus, fs):
            comb[float(xi)] = (float(nui), float(fi))
        cx = np.array(sorted(comb), dtype=float)
        cnu = np.array([comb[k][0] for k in cx], dtype=float)
        cf = np.array([comb[k][1] for k in cx], dtype=float)
        x_cs = _spline_zero_crossing(cx, cf)
        nu_cs = float(cubic_spline_not_a_knot(cx, cnu, np.array([x_cs]))[0])
        if abs(x_cs - x_ref) >= 0.0005 or abs(nu_cs - nu_ref) >= 0.2:
            raise ValueError(f"l=4 cubic-spline onset exceeds paper uncertainty for {eos} {m_lab}")

    # Coarser l=m=2 scan used only for the smooth guide curves of Figure 1
    scan_l2 = load_onset_scan_l2()
    if len(scan_l2) != 22:
        raise ValueError(f"Expected 22 rows in onset_scan_l2.csv, got {len(scan_l2)}")

    # Verify data/eos/apr4_adjusted_parameters.csv against data/eos/apr4_comparison.csv
    apr4_adj = load_apr4_adjusted_parameters()
    if len(apr4_adj) != 3:
        raise ValueError(f"Expected 3 rows in data/eos/apr4_adjusted_parameters.csv, got {len(apr4_adj)}")
    apr4_by_param = {r["parameter"]: r for r in apr4_adj}
    if set(apr4_by_param) != {"K_0", "log10_p_1", "Gamma_2"}:
        raise ValueError(f"Unexpected parameters in apr4_adjusted_parameters.csv: {list(apr4_by_param)}")
    apr4_segs = read_csv_rows(DATA / "eos" / "apr4_comparison.csv")
    c_cgs = 2.99792458e10
    rho1 = 10.0 ** 14.7
    exp_k0 = float(apr4_segs[0]["K"])
    exp_log10_p1 = math.log10((c_cgs ** 2) * float(apr4_segs[2]["K"]) * (rho1 ** float(apr4_segs[2]["Gamma"])))
    exp_g2 = float(apr4_segs[4]["Gamma"])
    if not math.isclose(float(apr4_by_param["K_0"]["adjusted_value"]), exp_k0, rel_tol=1e-12):
        raise ValueError("K_0 in apr4_adjusted_parameters.csv disagrees with apr4_comparison.csv")
    if not math.isclose(float(apr4_by_param["log10_p_1"]["adjusted_value"]), exp_log10_p1, abs_tol=1e-11):
        raise ValueError("log10_p_1 in apr4_adjusted_parameters.csv disagrees with apr4_comparison.csv")
    if not math.isclose(float(apr4_by_param["Gamma_2"]["adjusted_value"]), exp_g2, rel_tol=1e-12):
        raise ValueError("Gamma_2 in apr4_adjusted_parameters.csv disagrees with apr4_comparison.csv")
    expected_pub = {"K_0": 3.99874e-8, "log10_p_1": 34.269, "Gamma_2": 3.445}
    for pname, exp_val in expected_pub.items():
        if not math.isclose(float(apr4_by_param[pname]["published_value"]), exp_val, rel_tol=1e-12):
            raise ValueError(f"Published value mismatch for {pname} in apr4_adjusted_parameters.csv")

    # Verify data/frequency_uncertainties.csv (153 rows: 48*3 from Table A1 + 9 from Table A2)
    freq_unc = load_frequency_uncertainties()
    if len(freq_unc) != 153:
        raise ValueError(f"Expected 153 rows in frequency_uncertainties.csv, got {len(freq_unc)}")
    expected_freqs: dict[tuple[str, float, float, int, str], tuple[str, float]] = {}
    for r in a1_all:
        m_key = (r["eos"], float(r["M_nonrot_Msun"]), round(float(r["Omega_over_Omega_p"]), 9))
        for ell, br, col in (
            (2, "counter", "f_l2_counter_Hz"),
            (2, "co", "f_l2_co_Hz"),
            (3, "counter", "f_l3_counter_Hz"),
        ):
            expected_freqs[(*m_key, ell, br)] = ("A1", float(r[col]))
    for r in l4_rows:
        m_key = (r["eos"], float(r["M_nonrot_Msun"]), round(float(r["Omega_over_Omega_p"]), 9))
        expected_freqs[(*m_key, 4, "counter")] = ("A2", float(r["f_l4_counter_Hz"]))
    seen_fu: set[tuple[str, float, float, int, str]] = set()
    low_f_l2_rows: list[tuple[float, float, float]] = []
    for r in freq_unc:
        row_key = (
            r["eos"],
            float(r["M_nonrot_Msun"]),
            round(float(r["Omega_over_Omega_p"]), 9),
            int(r["ell"]),
            r["branch"],
        )
        if row_key not in expected_freqs or row_key in seen_fu:
            raise ValueError(f"Unexpected or duplicate row in frequency_uncertainties.csv: {row_key}")
        seen_fu.add(row_key)
        exp_tab, exp_f = expected_freqs[row_key]
        if r["table"] != exp_tab:
            raise ValueError(f"Table label mismatch in frequency_uncertainties.csv: {row_key}")
        f_val = float(r["f_Hz"])
        u_f = float(r["uncertainty_f_Hz"])
        rel_pct = float(r["rel_uncertainty_f_pct"])
        if not math.isclose(f_val, exp_f, rel_tol=1e-12, abs_tol=1e-9):
            raise ValueError(f"Frequency mismatch vs table_{exp_tab} in frequency_uncertainties.csv: {row_key}")
        if u_f <= 0.0:
            raise ValueError(f"Non-positive frequency uncertainty in frequency_uncertainties.csv: {row_key}")
        if not math.isclose(rel_pct, 100.0 * u_f / abs(f_val), rel_tol=1e-12, abs_tol=1e-12):
            raise ValueError(f"Relative uncertainty mismatch in frequency_uncertainties.csv: {row_key}")
        if float(r["Omega_over_Omega_p"]) > 0.0 and u_f >= 1.0:
            raise ValueError(f"Rotating frequency uncertainty >= 1 Hz: {row_key}, U_f={u_f}")
        if int(r["ell"]) == 2 and abs(f_val) < 70.0:
            low_f_l2_rows.append((f_val, u_f, 5.0 * rel_pct))
    if len(seen_fu) != 153 or len(low_f_l2_rows) != 12:
        raise ValueError(f"Unexpected coverage in frequency_uncertainties.csv: {len(seen_fu)}, low-f={len(low_f_l2_rows)}")
    for f_val, u_f, five_rel in low_f_l2_rows:
        if not (0.005 <= u_f <= 0.025):
            raise ValueError(f"Low-|f| l=2 uncertainty outside [0.005, 0.025] Hz: f={f_val}, U_f={u_f}")
        if five_rel > 0.3:
            raise ValueError(f"5x relative frequency uncertainty > 0.3%: f={f_val}, 5*rel={five_rel}%")
    worst_low = max(low_f_l2_rows, key=lambda item: item[2])
    if f"{abs(worst_low[0]):.1f}" != "26.5" or f"{worst_low[1]:.3f}" != "0.015":
        raise ValueError(f"Expected worst 5x relative uncertainty at |f|=26.5 Hz (U_f=0.015 Hz), got {worst_low}")

    # Verify data/tests_nonrotating_one_dimensional.csv (12 rows: 6 nonrotating stars x l=2,3)
    nonrot_1d = load_tests_nonrotating_one_dimensional()
    if len(nonrot_1d) != 12:
        raise ValueError(f"Expected 12 rows in tests_nonrotating_one_dimensional.csv, got {len(nonrot_1d)}")
    a1_stat = {
        (r["eos"], float(r["M_nonrot_Msun"])): r
        for r in a1_all
        if float(r["Omega_over_Omega_p"]) == 0.0
    }
    max_f_1d_pct = 0.0
    max_g_1d_pct = {2: 0.0, 3: 0.0}
    seen_1d: set[tuple[str, float, int]] = set()
    for r in nonrot_1d:
        eos, m_lab, ell = r["eos"], float(r["M_nonrot_Msun"]), int(r["ell"])
        k1d = (eos, m_lab, ell)
        if k1d in seen_1d or (eos, m_lab) not in a1_stat or ell not in (2, 3):
            raise ValueError(f"Unexpected row in tests_nonrotating_one_dimensional.csv: {k1d}")
        seen_1d.add(k1d)
        a_row = a1_stat[(eos, m_lab)]
        exp_f = float(a_row["f_l2_counter_Hz"] if ell == 2 else a_row["f_l3_counter_Hz"])
        exp_g = float(a_row["gamma_l2_counter_per_s"] if ell == 2 else a_row["gamma_l3_counter_per_s"])
        f_our = float(r["f_ours_Hz"])
        g_our = float(r["gamma_ours_per_s"])
        g_1d = float(r["gamma_1d_per_s"])
        g_rel = float(r["gamma_rel_diff_pct"])
        if not math.isclose(f_our, exp_f, rel_tol=1e-12, abs_tol=1e-9):
            raise ValueError(f"Nonrotating f_ours mismatch vs table_A1.csv: {k1d}")
        if not math.isclose(g_our, exp_g, rel_tol=1e-12, abs_tol=1e-12):
            raise ValueError(f"Nonrotating gamma_ours mismatch vs table_A1.csv: {k1d}")
        if not math.isclose(g_rel, 100.0 * (g_our - g_1d) / g_1d, rel_tol=1e-12, abs_tol=1e-12):
            raise ValueError(f"Nonrotating gamma_rel_diff_pct mismatch: {k1d}")
        max_g_1d_pct[ell] = max(max_g_1d_pct[ell], abs(g_rel))
        if not r["f_1d_Hz"].strip() or not r["f_rel_diff_pct"].strip():
            raise ValueError(f"Missing 1D frequency or relative difference in tests_nonrotating_one_dimensional.csv: {k1d}")
        f_1d = float(r["f_1d_Hz"])
        f_rel = float(r["f_rel_diff_pct"])
        if not math.isclose(f_rel, 100.0 * (f_our - f_1d) / f_1d, rel_tol=1e-12, abs_tol=1e-12):
            raise ValueError(f"Nonrotating f_rel_diff_pct mismatch: {k1d}")
        max_f_1d_pct = max(max_f_1d_pct, abs(f_rel))
    if max_f_1d_pct >= 0.03:
        raise ValueError(f"Nonrotating 1D frequency disagreement >= 0.03%: {max_f_1d_pct}%")
    if round(max_g_1d_pct[2], 3) != 0.054 or round(max_g_1d_pct[3], 2) != 0.25:
        raise ValueError(f"Nonrotating 1D rate disagreement mismatch: l=2 {max_g_1d_pct[2]}%, l=3 {max_g_1d_pct[3]}%")

    # Verify data/onset_T_over_W_published_formula.csv (6 sequences, Morsink et al. 1999)
    tw_pub = load_onset_t_over_w_published_formula()
    if len(tw_pub) != 6:
        raise ValueError(f"Expected 6 rows in onset_T_over_W_published_formula.csv, got {len(tw_pub)}")
    expected_m_max = {"SLy4": 2.04, "Nucleonic RMF": 2.11, "Hyperonic RMF": 2.03}
    tw_by_key = {(r["eos"], float(r["M_nonrot_label_Msun"])): r for r in tw}
    below_pcts: list[float] = []
    for r, (eos, m_lab) in zip(tw_pub, SEQUENCE_ORDER):
        if (r["eos"], float(r["M_nonrot_label_Msun"])) != (eos, m_lab):
            raise ValueError(f"Sequence order mismatch in onset_T_over_W_published_formula.csv: {r}")
        m_on = float(r["M_onset_l2_Msun"])
        m_max = float(r["M_max_nonrot_Msun"])
        if not math.isclose(m_max, expected_m_max[eos], rel_tol=1e-12, abs_tol=1e-12):
            raise ValueError(f"Unexpected M_max_nonrot_Msun for {eos}: {m_max}")
        tw_form = float(r["T_over_W_onset_l2_formula"])
        tw_ours = float(r["T_over_W_onset_l2_ours"])
        rel_diff = float(r["rel_diff_pct"])
        exp_form = eval_morsink_1999_onset_t_over_w(m_on, m_max)
        if not math.isclose(tw_form, exp_form, rel_tol=1e-12, abs_tol=1e-12):
            raise ValueError(f"Morsink et al. (1999) formula mismatch for {eos} {m_lab}: {tw_form} vs {exp_form}")
        exp_ours = float(tw_by_key[(eos, m_lab)]["T_over_W_onset_l2"])
        if not math.isclose(tw_ours, exp_ours, rel_tol=1e-12, abs_tol=1e-12):
            raise ValueError(f"T/|W| onset mismatch vs onset_T_over_W.csv for {eos} {m_lab}: {tw_ours} vs {exp_ours}")
        if not (tw_ours > tw_form):
            raise ValueError(f"Expected our T/|W| onset > published formula for {eos} {m_lab}")
        exp_rel = 100.0 * (tw_form - tw_ours) / tw_ours
        if not math.isclose(rel_diff, exp_rel, rel_tol=1e-12, abs_tol=1e-11):
            raise ValueError(f"rel_diff_pct mismatch in onset_T_over_W_published_formula.csv for {eos} {m_lab}")
        below_pcts.append(-rel_diff)
    if round(min(below_pcts)) != 14 or round(max(below_pcts)) != 22:
        raise ValueError(
            f"Expected published T/|W| formula 14--22% below ours, got {min(below_pcts):.2f}--{max(below_pcts):.2f}%"
        )

    # Verify data/fixed_spacetime_published_formulas.csv (48 models, Doneva 2013 & Doneva-Kokkotas 2015)
    fs_all = load_fixed_spacetime()
    fs_pub = load_fixed_spacetime_published_formulas()
    if len(fs_pub) != 48:
        raise ValueError(f"Expected 48 rows in fixed_spacetime_published_formulas.csv, got {len(fs_pub)}")
    fc_mi = {
        (r["eos"], float(r["M_nonrot_label_Msun"]), round(float(r["Omega_over_Omega_p"]), 9)): (
            float(r["M_formula_Msun"]),
            float(r["I_formula_1e45_g_cm2"]),
        )
        for r in formula_cmp
    }
    for r_pub, r_a1, r_fs in zip(fs_pub, a1_all, fs_all):
        eos, m_lab = r_pub["eos"], float(r_pub["M_nonrot_Msun"])
        x_val = float(r_pub["Omega_over_Omega_p"])
        nu = float(r_pub["spin_frequency_Hz"])
        if (eos, m_lab) != (r_a1["eos"], float(r_a1["M_nonrot_Msun"])):
            raise ValueError(f"Model order mismatch in fixed_spacetime_published_formulas.csv: {eos} {m_lab}")
        if not math.isclose(x_val, float(r_a1["Omega_over_Omega_p"]), rel_tol=1e-12, abs_tol=1e-12):
            raise ValueError(f"Omega/Omega_p mismatch in fixed_spacetime_published_formulas.csv: {eos} {m_lab} {x_val}")
        if not math.isclose(nu, float(r_a1["spin_frequency_Hz"]), rel_tol=1e-12, abs_tol=1e-12):
            raise ValueError(f"Spin frequency mismatch in fixed_spacetime_published_formulas.csv: {eos} {m_lab} {x_val}")
        m_use = float(r_pub["M_formula_Msun"])
        i_use = float(r_pub["I_formula_1e45_g_cm2"])
        if x_val > 0.0:
            exp_m, exp_i = fc_mi[(eos, m_lab, round(x_val, 9))]
            if not (math.isclose(m_use, exp_m, rel_tol=1e-12) and math.isclose(i_use, exp_i, rel_tol=1e-12)):
                raise ValueError(f"M/I formula input mismatch vs formula_comparison_full_GR.csv: {eos} {m_lab} {x_val}")
        sref = seq_by_key[(eos, m_lab)]
        r0 = float(r_pub["R_nonrot_km"])
        nu_max = float(r_pub["nu_max_Hz"])
        if not (
            math.isclose(r0, float(sref["R_nonrot_km"]), rel_tol=1e-12)
            and math.isclose(nu_max, float(sref["nu_max_Hz"]), rel_tol=1e-12)
        ):
            raise ValueError(f"Sequence R_nonrot/nu_max mismatch in fixed_spacetime_published_formulas.csv: {eos} {m_lab}")
        m0 = float(r_pub["M_nonrot_formula_Msun"])
        exp_d13_eq29 = eval_doneva_2013_l2_counter_hz(m0, r0, nu, nu_k_hz=None)
        exp_d13_ex = eval_doneva_2013_l2_counter_hz(m0, r0, nu, nu_k_hz=nu_max)
        exp_dk15 = eval_doneva_2015_l2_counter_hz(m_use, i_use, nu)
        f_d13_eq29 = float(r_pub["f_l2_counter_doneva2013_eq29_nuK_Hz"])
        f_d13_ex = float(r_pub["f_l2_counter_doneva2013_exact_nu_max_Hz"])
        f_dk15 = float(r_pub["f_l2_counter_doneva2015_Hz"])
        if not (
            math.isclose(f_d13_eq29, exp_d13_eq29, rel_tol=1e-12, abs_tol=1e-11)
            and math.isclose(f_d13_ex, exp_d13_ex, rel_tol=1e-12, abs_tol=1e-11)
            and math.isclose(f_dk15, exp_dk15, rel_tol=1e-12, abs_tol=1e-11)
        ):
            raise ValueError(f"Published fixed-spacetime formula value mismatch for {eos} {m_lab} {x_val}")
        if not (f_d13_eq29 > 0.0 and f_d13_ex > 0.0 and f_dk15 > 0.0):
            raise ValueError(f"Unexpected sign change in fixed_spacetime_published_formulas.csv: {eos} {m_lab} {x_val}")
        if not math.isclose(
            float(r_pub["f_l2_counter_fixed_spacetime_ours_Hz"]),
            float(r_fs["f_l2_counter_Hz"]),
            rel_tol=1e-12,
            abs_tol=1e-9,
        ):
            raise ValueError(f"Fixed-spacetime frequency mismatch vs fixed_spacetime.csv: {eos} {m_lab} {x_val}")
        if not math.isclose(
            float(r_pub["f_l2_counter_full_GR_ours_Hz"]),
            float(r_a1["f_l2_counter_Hz"]),
            rel_tol=1e-12,
            abs_tol=1e-9,
        ):
            raise ValueError(f"Full-GR frequency mismatch vs table_A1.csv: {eos} {m_lab} {x_val}")

    # Verify data/fixed_spacetime_second_modes.csv (4 RMF stars at Omega/Omega_p = 0.99)
    fs_sec = load_fixed_spacetime_second_modes()
    if len(fs_sec) != 4:
        raise ValueError(f"Expected 4 rows in fixed_spacetime_second_modes.csv, got {len(fs_sec)}")
    fs_l3_by_key = {(r["eos"], float(r["M_nonrot_label_Msun"])): r for r in fs_l3}
    expected_rmf_order = [
        ("Nucleonic RMF", 1.8),
        ("Nucleonic RMF", 1.4),
        ("Hyperonic RMF", 1.8),
        ("Hyperonic RMF", 1.4),
    ]
    expected_tab4_paren = {
        ("Nucleonic RMF", 1.4): ("$-234.0$", "3.8", "yr", "500"),
        ("Hyperonic RMF", 1.4): ("$-216.9$", "7.4", "yr", "800"),
    }
    max_1p8_change_pct = 0.0
    for r_sec, (eos, m_lab) in zip(fs_sec, expected_rmf_order):
        if (r_sec["eos"], float(r_sec["M_nonrot_Msun"])) != (eos, m_lab):
            raise ValueError(f"Unexpected RMF sequence order in fixed_spacetime_second_modes.csv: {r_sec}")
        fs_ref = fs_l3_by_key[(eos, m_lab)]
        tau_gr = float(r_sec["tau_full_GR_s"])
        rat_p = float(r_sec["tau_ratio_primary_fixed_over_full_GR"])
        f2 = float(r_sec["f_second_mode_Hz"])
        tau2 = float(r_sec["tau_second_mode_s"])
        rat2 = float(r_sec["tau_ratio_second_mode_fixed_over_full_GR"])
        sk_p = float(r_sec["f_mode_character_share_primary"])
        sk_2 = float(r_sec["f_mode_character_share_second_mode"])
        if not (0.0 < sk_2 < sk_p < 1.0):
            raise ValueError(f"Unexpected f-mode character shares for {eos} {m_lab}: {sk_p}, {sk_2}")
        if not (
            math.isclose(tau_gr, float(fs_ref["tau_0p99_full_GR_s"]), rel_tol=1e-12)
            and math.isclose(float(r_sec["f_primary_mode_Hz"]), float(fs_ref["f_0p99_fixed_spacetime_Hz"]), rel_tol=1e-12)
            and math.isclose(float(r_sec["tau_primary_mode_s"]), float(fs_ref["tau_0p99_fixed_spacetime_s"]), rel_tol=1e-12)
            and math.isclose(rat_p, float(fs_ref["tau_ratio_0p99_fixed_over_full_GR"]), rel_tol=1e-12)
            and math.isclose(float(r_sec["tau_primary_mode_s"]) / tau_gr, rat_p, rel_tol=1e-12)
            and math.isclose(tau2 / tau_gr, rat2, rel_tol=1e-12)
        ):
            raise ValueError(f"Primary/second mode ratio or l3 mismatch in fixed_spacetime_second_modes.csv: {eos} {m_lab}")
        exp_pct_chg = 100.0 * (rat2 - rat_p) / rat_p
        if not math.isclose(float(r_sec["ratio_change_second_vs_primary_pct"]), exp_pct_chg, rel_tol=1e-12, abs_tol=1e-11):
            raise ValueError(f"ratio_change_second_vs_primary_pct mismatch for {eos} {m_lab}")
        if m_lab == 1.4:
            if r_sec["shown_in_table4_parentheses"] != "yes":
                raise ValueError(f"Expected shown_in_table4_parentheses=yes for {eos} {m_lab}")
            if not (
                math.isclose(f2, float(fs_ref["f_0p99_fixed_spacetime_second_mode_Hz"]), rel_tol=1e-12)
                and math.isclose(tau2, float(fs_ref["tau_0p99_fixed_spacetime_second_mode_s"]), rel_tol=1e-12)
                and math.isclose(rat2, float(fs_ref["tau_ratio_0p99_second_mode_fixed_over_full_GR"]), rel_tol=1e-12)
            ):
                raise ValueError(f"1.4 Msun second-mode mismatch vs fixed_spacetime_l3_onset_and_growth.csv: {eos}")
            num2, unit2 = _tau_parts_table2(tau2)
            got_paren = (_fmt_signed_math(f2, 1), num2, unit2, _fmt_ratio_table4(rat2))
            if got_paren != expected_tab4_paren[(eos, m_lab)]:
                raise ValueError(f"Table IV parenthesized values mismatch for {eos} {m_lab}: {got_paren}")
        else:
            if r_sec["shown_in_table4_parentheses"] != "no":
                raise ValueError(f"Expected shown_in_table4_parentheses=no for {eos} {m_lab}")
            max_1p8_change_pct = max(max_1p8_change_pct, abs(exp_pct_chg))
    if round(max_1p8_change_pct) != 26 or not (26.0 < max_1p8_change_pct < 26.5):
        raise ValueError(f"Expected max 1.8 Msun second-mode ratio change about 26%, got {max_1p8_change_pct:.3f}%")

    # Verify data/table_comparison_chi0p57.csv (APR4 spin-frequency calibration check at chi = 0.57)
    cmp57 = load_table_comparison_chi0p57()
    if len(cmp57) != 1:
        raise ValueError(f"Expected 1 row in table_comparison_chi0p57.csv, got {len(cmp57)}")
    c57 = cmp57[0]
    nu_ref_57 = float(c57["spin_frequency_ref_Hz"])
    nu_our_57 = float(c57["spin_frequency_this_work_Hz"])
    diff_57 = float(c57["spin_diff_Hz"])
    rel_57 = float(c57["spin_rel_diff_pct"])
    if not math.isclose(float(c57["chi"]), 0.57, abs_tol=1e-12):
        raise ValueError(f"Unexpected chi in table_comparison_chi0p57.csv: {c57['chi']}")
    if f"{nu_ref_57:.1f}" != "1165.9" or f"{nu_our_57:.1f}" != "1166.0":
        raise ValueError(f"Unexpected chi=0.57 spin frequencies: ref={nu_ref_57}, ours={nu_our_57}")
    if not (
        math.isclose(diff_57, nu_our_57 - nu_ref_57, abs_tol=1e-9)
        and math.isclose(rel_57, 100.0 * (nu_our_57 - nu_ref_57) / nu_ref_57, rel_tol=1e-12, abs_tol=1e-12)
        and abs(rel_57) < 0.05
    ):
        raise ValueError(f"Spin frequency difference mismatch in table_comparison_chi0p57.csv: {c57}")

    # ---- Version 1.2.0: the 13 comparisons of the two ways to obtain the rates (Sec. II F) and the uncertainties
    # that contain their largest difference (Table A1 without note b, and Table III).
    a1_rows = load_table_a1()
    cmp_rows = load_comparison()
    for r in two_ways:
        if r["eos"] == "APR4":
            src = [q for q in cmp_rows if math.isclose(float(q["Omega_over_Omega_p"]), float(r["Omega_over_Omega_p"]), abs_tol=1e-9)]
            f_src = abs(float(src[0]["f_this_work_Hz"])) if len(src) == 1 else None
        else:
            src = [
                q
                for q in a1_rows
                if q["eos"] == r["eos"]
                and q["M_nonrot_Msun"] == r["M_nonrot_label_Msun"]
                and math.isclose(float(q["Omega_over_Omega_p"]), float(r["Omega_over_Omega_p"]), abs_tol=1e-9)
            ]
            col = "f_l2_counter_Hz" if r["branch"] == "counter" else "f_l2_co_Hz"
            f_src = abs(float(src[0][col])) if len(src) == 1 else None
        if f_src is None or not math.isclose(float(r["abs_f_Hz"]), f_src, rel_tol=1e-12):
            raise ValueError(f"abs_f_Hz of tests_two_ways.csv does not match Table A1 or Table III: {r}")
    hi = [r for r in two_ways if float(r["abs_f_Hz"]) >= 300.0]
    lo = [r for r in two_ways if float(r["abs_f_Hz"]) < 300.0]
    if (len(hi), len(lo)) != (6, 7):
        raise ValueError(f"Expected 6 rates with |f| >= 300 Hz and 7 with |f| < 300 Hz, got {len(hi)} and {len(lo)}")
    d_hi = [abs(float(r["rel_diff_pct"])) for r in hi]
    d_lo = [abs(float(r["rel_diff_pct"])) for r in lo]
    f_hi = [float(r["abs_f_Hz"]) for r in hi]
    f_lo = [float(r["abs_f_Hz"]) for r in lo]
    if not (f"{min(d_hi):.1f}" == "0.2" and f"{max(d_hi):.1f}" == "0.4" and f"{min(f_hi):.0f}" == "308" and f"{max(f_hi):.0f}" == "2959"):
        raise ValueError("Sec. II F: 0.2-0.4% for six rates with |f| = 308-2959 Hz is not reproduced")
    if not (f"{min(d_lo):.1f}" == "1.0" and f"{max(d_lo):.1f}" == "2.0" and f"{min(f_lo):.0f}" == "131" and f"{max(f_lo):.0f}" == "249"):
        raise ValueError("Sec. II F: 1.0-2.0% for seven rates with |f| = 131-249 Hz is not reproduced")
    lowest_f = min(lo, key=lambda r: float(r["abs_f_Hz"]))
    if abs(float(lowest_f["rel_diff_pct"])) >= max(d_lo):
        raise ValueError("Sec. II F: the difference must not grow towards the lowest |f|")
    counts = {e: sum(r["eos"] == e for r in two_ways) for e in ("SLy4", "Nucleonic RMF", "Hyperonic RMF", "APR4")}
    if counts != {"SLy4": 7, "Nucleonic RMF": 3, "Hyperonic RMF": 1, "APR4": 2}:
        raise ValueError(f"Unexpected composition of tests_two_ways.csv: {counts}")
    largest_two_ways = max(abs(float(r["rel_diff_pct"])) for r in two_ways)
    if f"{largest_two_ways:.1f}" != "2.0":
        raise ValueError(f"Largest of the 13 differences is {largest_two_ways}, expected 2.0%")
    indep_l2 = max(abs(float(r["gamma_rel_diff_pct"])) for r in nonrot_1d if r["ell"] == "2")
    floor_a1 = math.hypot(largest_two_ways, indep_l2)
    eleven = [
        q
        for q in a1_rows
        if q["method_l2_counter"] == "energy_balance" and q["dissipation_limit_l2_counter"] == "extrapolated_to_zero"
    ]
    if len(eleven) != 11:
        raise ValueError(f"Expected 11 energy-balance rates without note b, got {len(eleven)}")
    for q in eleven:
        if float(q["rel_uncertainty_l2_counter_pct"]) < floor_a1 - 1e-9:
            raise ValueError(
                "Uncertainty of an energy-balance rate in data/table_A1.csv is smaller than the largest difference of the "
                f"two ways (with the independent-code difference): {q['eos']} {q['M_nonrot_Msun']} {q['Omega_over_Omega_p']}"
            )
    for q in cmp_rows:
        if q["method_this_work"] == "energy_balance" and float(q["rel_uncertainty_this_work_pct"]) < largest_two_ways - 1e-9:
            raise ValueError(f"Uncertainty in data/table_comparison.csv is smaller than the largest difference of the two ways: {q}")
    all_unc = [
        float(q[c])
        for q in a1_rows
        for c in ("rel_uncertainty_l2_counter_pct", "rel_uncertainty_l2_co_pct", "rel_uncertainty_l3_counter_pct")
    ]
    above = sorted(v for v in all_unc if v > 2.3)
    if len(all_unc) != 144 or sum(v <= 2.3 for v in all_unc) != 138 or len(above) != 6:
        raise ValueError("Sec. III / Conclusions: 2.3% or less for 138 of 144 rates is not reproduced")
    if not (f"{above[0]:.1f}" == "2.9" and f"{above[1]:.1f}" == "3.4" and f"{above[2]:.1f}" == "4.7" and f"{above[-1]:.0f}" == "15"):
        raise ValueError(f"Largest uncertainties of Table A1 differ from 2.9, 3.4 and 4.7-15%: {above}")

    # ---- Version 1.2.0: smallest fixed-spacetime frequency on two grids and with three values of the dissipation (Sec. IV B)
    grids = load_test_fixed_spacetime_grids()
    if len(grids) != 8:
        raise ValueError(f"Expected 8 rows in test_fixed_spacetime_grids.csv, got {len(grids)}")
    fs_all = load_fixed_spacetime()
    fs_second = load_fixed_spacetime_second_modes()
    for r in grids:
        f0 = float(r["f_grid_3120x24_Hz"])
        if float(r["f_dissipation_1p0_Hz"]) != f0:
            raise ValueError(f"f_dissipation_1p0_Hz must equal the frequency on the 3120x24 grid: {r}")
        if r["fixed_spacetime_mode"] == "second":
            ref = [q for q in fs_second if q["eos"] == r["eos"] and q["M_nonrot_Msun"] == r["M_nonrot_Msun"]]
            f_ref = float(ref[0]["f_second_mode_Hz"]) if len(ref) == 1 else None
        else:
            ref = [q for q in fs_all if q["eos"] == r["eos"] and q["M_nonrot_Msun"] == r["M_nonrot_Msun"]
                   and float(q["Omega_over_Omega_p"]) > 0.985]
            f_ref = float(ref[0][f"f_l{r['ell']}_counter_Hz"]) if len(ref) == 1 else None
        # The 3120x24 frequency of this test reproduces data/fixed_spacetime*.csv to 2e-8 in seven of the eight rows. The
        # l=2 frequency of the hyperonic 1.4 Msun star is 0.12% higher here (see docs/DATA_DICTIONARY.md); the row of the
        # paper's 27.9 Hz (SLy4, 1.8 Msun, l=2) must agree to 1e-9.
        tol = 1e-9 if (r["eos"], r["M_nonrot_Msun"], r["ell"]) == ("SLy4", "1.8", "2") else 2e-3
        if f_ref is None or not math.isclose(f0, f_ref, rel_tol=tol):
            raise ValueError(f"Frequency on the 3120x24 grid does not match data/fixed_spacetime*.csv: {r}")
    smallest_all = min(fs_all, key=lambda q: float(q["f_l2_counter_Hz"]))
    l2 = [r for r in grids if r["ell"] == "2"]
    l2_min = min(l2, key=lambda r: float(r["f_grid_3120x24_Hz"]))
    if not (
        (l2_min["eos"], l2_min["M_nonrot_Msun"]) == (smallest_all["eos"], smallest_all["M_nonrot_Msun"]) == ("SLy4", "1.8")
        and f"{float(l2_min['f_grid_3120x24_Hz']):.1f}" == "27.9"
    ):
        raise ValueError("Sec. IV B: the smallest l=m=2 frequency with a fixed spacetime is not 27.9 Hz in the SLy4 star of 1.8 Msun")
    cols = ("f_grid_3999x32_Hz", "f_dissipation_0p5_Hz", "f_dissipation_1p0_Hz", "f_dissipation_2p0_Hz")
    f_small = float(l2_min["f_grid_3120x24_Hz"])
    change = max(abs(float(l2_min[c]) - f_small) for c in cols)
    if not change < 0.1:
        raise ValueError(f"Sec. IV B: the smallest frequency changes by {change} Hz (more than 0.1 Hz)")

    return dict(
        onset_t_over_w_rows=len(tw),
        fixed_spacetime_l3_rows=len(fs_l3),
        polytropes_full_gr_rows=len(poly_gr),
        polytropes_fixed_spacetime_rows=len(poly_fs),
        two_ways_rows=len(two_ways),
        far_zone_rows=len(far_zone),
        formula_comparison_full_gr_rows=len(formula_cmp),
        onset_stars_l2_rows=len(stars_l2),
        onset_scan_l3_rows=len(scan_l3),
        onset_scan_l4_rows=len(scan_l4),
        apr4_adjusted_parameters_rows=len(apr4_adj),
        fig2_models_with_I=len(fig2_growing),
        frequency_uncertainties_rows=len(freq_unc),
        nonrotating_one_dimensional_rows=len(nonrot_1d),
        fixed_spacetime_published_formulas_rows=len(fs_pub),
        fixed_spacetime_second_modes_rows=len(fs_sec),
        table_comparison_chi0p57_rows=len(cmp57),
        test_fixed_spacetime_grids_rows=len(grids),
        onset_t_over_w_published_formula_rows=len(tw_pub),
    )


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

        if gen_text != ref_text:
            raise ValueError(f"LaTeX mismatch in {name}.tex compared with reference/tables/{name}.tex")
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
