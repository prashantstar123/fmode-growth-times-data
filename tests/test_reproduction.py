"""Unit tests for data integrity, interpolation, tables, and figure reproduction."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

from reproduction import figures, interp, tables, verify
from reproduction.data import (
    REFERENCE,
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
    load_quadrupole,
    load_sequences,
    load_table_a1,
    load_table_comparison_chi0p57,
    load_test_far_zone,
    load_test_fixed_spacetime_grids,
    load_tests_nonrotating_one_dimensional,
    load_tests_polytropes_fixed_spacetime,
    load_tests_polytropes_full_gr,
    load_tests_two_ways,
)


class ReproductionTests(unittest.TestCase):
    def test_input_manifest(self):
        n = verify.verify_inputs()
        self.assertEqual(n, 44)

    def test_eos_continuity_and_l4(self):
        res = verify.verify_eos_and_l4()
        self.assertLess(res["eos_max_pressure_rel_jump"], 1e-11)
        self.assertEqual(res["l4_models"], 9)
        self.assertEqual(res["l4_onsets"], 3)

    def test_supplementary_datasets(self):
        res = verify.verify_supplementary_datasets()
        self.assertEqual(
            res,
            {
                "onset_t_over_w_rows": 6,
                "fixed_spacetime_l3_rows": 6,
                "polytropes_full_gr_rows": 24,
                "polytropes_fixed_spacetime_rows": 32,
                "two_ways_rows": 13,
                "far_zone_rows": 3,
                "formula_comparison_full_gr_rows": 126,
                "onset_stars_l2_rows": 24,
                "onset_scan_l3_rows": 18,
                "onset_scan_l4_rows": 9,
                "apr4_adjusted_parameters_rows": 3,
                "fig2_models_with_I": 18,
                "frequency_uncertainties_rows": 153,
                "nonrotating_one_dimensional_rows": 12,
                "fixed_spacetime_published_formulas_rows": 48,
                "fixed_spacetime_second_modes_rows": 4,
                "table_comparison_chi0p57_rows": 1,
                "test_fixed_spacetime_grids_rows": 8,
                "onset_t_over_w_published_formula_rows": 6,
            },
        )

    def test_tables_match_reference_cells(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_tab = Path(tmp) / "tables"
            tables.generate_all(out_tab)
            counts = verify.verify_tables(out_tab)
            self.assertEqual(
                counts,
                {
                    "table1": 42,
                    "table2": 84,
                    "table3": 48,
                    "table4": 66,
                    "tableA1": 624,
                    "tableA2": 54,
                },
            )
            self.assertEqual(sum(counts.values()), 918)
            t3_text = (out_tab / "table3.tex").read_text(encoding="utf-8")
            self.assertNotIn("~days", t3_text)
            for token in ("239~d", "208(4)~d", "103~d", "118(2)~d"):
                self.assertIn(token, t3_text)

    def test_verify_tables_fails_if_one_cell_differs(self):
        """Mutating any single cell in any of the six tables must cause verify_tables to fail."""
        with tempfile.TemporaryDirectory() as tmp:
            out_tab = Path(tmp) / "tables"
            tables.generate_all(out_tab)
            for name in tables.TABLE_NAMES:
                path = out_tab / f"{name}.tex"
                original = path.read_text(encoding="utf-8")
                lines = original.splitlines()
                # Pick first data line (skip \multicolumn / \hline)
                target_idx = next(
                    i
                    for i, ln in enumerate(lines)
                    if ln.strip() and ln.strip() != r"\hline" and not ln.strip().startswith(r"\multicolumn")
                )
                row_line = lines[target_idx]
                assert row_line.endswith(r"\\")
                parts = row_line[:-2].split("&")
                # Perturb the last cell by changing one character
                parts[-1] = " " + parts[-1].strip() + "X "
                mutated_lines = list(lines)
                mutated_lines[target_idx] = "&".join(parts).rstrip() + r" \\"
                path.write_text("\n".join(mutated_lines) + "\n", encoding="utf-8")
                try:
                    with self.assertRaises(ValueError) as ctx:
                        verify.verify_tables(out_tab)
                    self.assertIn(f"Cell mismatch in {name}", str(ctx.exception))
                finally:
                    path.write_text(original, encoding="utf-8")

    def test_verify_tables_fails_if_reference_cell_differs(self):
        """A single-cell difference in reference/table_cells.json must fail verification."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp)
            out_tab = tmp_root / "tables"
            tables.generate_all(out_tab)
            ref_copy = tmp_root / "reference"
            (ref_copy / "tables").mkdir(parents=True)
            for name in tables.TABLE_NAMES:
                (ref_copy / "tables" / f"{name}.tex").write_text(
                    (REFERENCE / "tables" / f"{name}.tex").read_text(encoding="utf-8"),
                    encoding="utf-8",
                )
            cells = json.loads((REFERENCE / "table_cells.json").read_text(encoding="utf-8"))
            cells["table4"][0][-1] = "5.3"
            (ref_copy / "table_cells.json").write_text(json.dumps(cells), encoding="utf-8")
            with mock.patch.object(verify, "REFERENCE", ref_copy):
                with self.assertRaises(ValueError) as ctx:
                    verify.verify_tables(out_tab)
                self.assertIn("Cell mismatch in table4[0,10]", str(ctx.exception))

    def test_figures_match_reference_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_fig = Path(tmp) / "figures"
            figures.render_all(out_fig)
            res = verify.verify_figures(out_fig)
            self.assertEqual(len(res["pdf_hashes"]), 6)
            self.assertEqual(res["plotted_data_rows"]["figure1_data.csv"], 48)
            self.assertEqual(res["plotted_data_rows"]["figure2_data.csv"], 18)
            self.assertEqual(res["plotted_data_rows"]["figure3_data.csv"], 48)
            self.assertEqual(res["plotted_data_rows"]["figure4_data.csv"], 42)
            self.assertEqual(res["plotted_data_rows"]["figure5_data.csv"], 96)

    def test_physical_sign_conventions(self):
        a1 = load_table_a1()
        self.assertEqual(len(a1), 48)
        growing_l2 = [r for r in a1 if float(r["gamma_l2_counter_per_s"]) > 0.0]
        growing_l3 = [r for r in a1 if float(r["gamma_l3_counter_per_s"]) > 0.0]
        self.assertEqual(len(growing_l2), 18)
        self.assertEqual(len(growing_l3), 24)
        for r in a1:
            self.assertLess(float(r["f_l2_counter_Hz"]) * float(r["gamma_l2_counter_per_s"]), 0.0)
            self.assertLess(float(r["f_l3_counter_Hz"]) * float(r["gamma_l3_counter_per_s"]), 0.0)
            self.assertLess(float(r["gamma_l2_co_per_s"]), 0.0)
        fs = load_fixed_spacetime()
        self.assertTrue(all(float(r["f_l2_counter_Hz"]) > 0.0 for r in fs))
        self.assertEqual(len(load_quadrupole()), 48)
        self.assertEqual(len(load_sequences()), 6)

    def test_paper_summary_bounds_from_new_data(self):
        tw = load_onset_t_over_w()
        self.assertAlmostEqual(min(float(r["T_over_W_onset_l2"]) for r in tw), 0.0835, places=4)
        self.assertAlmostEqual(max(float(r["T_over_W_onset_l2"]) for r in tw), 0.1015, places=4)
        self.assertAlmostEqual(min(float(r["T_over_W_onset_l3"]) for r in tw), 0.0555, places=4)
        self.assertAlmostEqual(max(float(r["T_over_W_onset_l3"]) for r in tw), 0.0692, places=4)

        fs_l3 = load_fixed_spacetime_l3()
        self.assertAlmostEqual(
            min(float(r["Omega_over_Omega_p_onset_l3_fixed_spacetime"]) for r in fs_l3),
            0.623,
            places=3,
        )
        self.assertAlmostEqual(
            max(float(r["Omega_over_Omega_p_onset_l3_fixed_spacetime"]) for r in fs_l3),
            0.809,
            places=3,
        )

        poly_gr = load_tests_polytropes_full_gr()
        self.assertLess(max(abs(float(r["diff_grid_3120x50_Hz"])) for r in poly_gr), 9.0)
        ten = [r for r in poly_gr if r["star"] not in ("BU9", "BUK")]
        self.assertLess(max(abs(float(r["diff_finer_grids_Hz"])) for r in ten), 7.0)

        poly_fs = load_tests_polytropes_fixed_spacetime()
        zink = [abs(float(r["rel_diff_pct"])) for r in poly_fs if r["test_group"] == "zink2010_polytropes"]
        self.assertEqual(sum(v <= 2.3 for v in zink), 19)
        self.assertEqual(sum(v > 2.3 for v in zink), 1)
        nonrot = [abs(float(r["rel_diff_pct"])) for r in poly_fs if r["test_group"] == "nonrotating_1d_check"]
        self.assertLess(max(nonrot), 0.03)

        two = [abs(float(r["rel_diff_pct"])) for r in load_tests_two_ways()]
        self.assertAlmostEqual(min(two), 0.18, places=2)
        self.assertAlmostEqual(max(two), 2.00, places=2)

        far = [abs(float(r["rel_diff_pct"])) for r in load_test_far_zone()]
        self.assertAlmostEqual(max(far), 1.13, places=2)

    def test_formula_comparison_krueger_2026_rms(self):
        """RMS deviations from Krueger (2026) Eq. (12) must be 20, 13, 95 Hz and 1.0, 2.5, 4.1%."""
        rows = load_formula_comparison_full_gr()
        self.assertEqual(len(rows), 126)
        expected = {
            (2, "counter"): (20, 1.0),
            (2, "co"): (13, 2.5),
            (3, "counter"): (95, 4.1),
        }
        for (ell, branch), (exp_hz, exp_pct) in expected.items():
            sub = [r for r in rows if int(r["ell"]) == ell and r["branch"] == branch]
            self.assertEqual(len(sub), 42)
            diff_hz = np.array([float(r["diff_Hz"]) for r in sub], dtype=float)
            diff_pct = np.array([float(r["rel_diff_pct"]) for r in sub], dtype=float)
            rms_hz = float(np.sqrt(np.mean(diff_hz ** 2)))
            rms_pct = float(np.sqrt(np.mean(diff_pct ** 2)))
            self.assertEqual(round(rms_hz), exp_hz)
            self.assertEqual(round(rms_pct, 1), exp_pct)
            # Also verify every row directly reproduces Eq. (12) from (M, I, nu)
            for r in sub:
                sig_kr = verify.eval_krueger_2026_hz(
                    float(r["M_formula_Msun"]),
                    float(r["I_formula_1e45_g_cm2"]),
                    float(r["spin_frequency_Hz"]),
                    ell,
                    branch,
                )
                nu = float(r["spin_frequency_Hz"])
                f_rot_formula = sig_kr + ell * nu if branch == "counter" else sig_kr - ell * nu
                self.assertAlmostEqual(float(r["f_rot_formula_Hz"]), f_rot_formula, places=10)

    def test_onset_scans_reproduce_table2_onsets(self):
        """Table I/II onsets and uncertainties for l=2,3,4 follow from onset_stars_l2.csv and onset_scan_l{3,4}.csv."""
        seqs = {(r["eos"], float(r["M_nonrot_label_Msun"])): r for r in load_sequences()}
        _, on4_rows = load_l4()
        on4 = {(r["eos"], float(r["M_nonrot_Msun"])): r for r in on4_rows}
        tab1_cells, _ = tables.build_table1()
        tab1_by_seq = {}
        cur_eos = ""
        for row in tab1_cells:
            if row[0]:
                cur_eos = row[0]
            m_lab = 1.8 if float(row[1]) > 1.6 else 1.4
            tab1_by_seq[(cur_eos, m_lab)] = row
        tab2_cells, _ = tables.build_table2()
        tab2_by_seq = {}
        cur_eos = ""
        for row in tab2_cells:
            if row[0]:
                cur_eos = row[0]
            m_lab = 1.8 if float(row[1]) > 1.6 else 1.4
            tab2_by_seq[(cur_eos, m_lab)] = row
        grid_allowance_x = 0.00003

        # l=m=2: 4-star cubic polynomial in axis_ratio vs bracketing straight line
        st2 = load_onset_stars_l2()
        self.assertEqual(len(st2), 24)
        for (eos, m_lab), sref in seqs.items():
            pts = [r for r in st2 if r["eos"] == eos and float(r["M_nonrot_Msun"]) == m_lab]
            self.assertEqual(len(pts), 4)
            ar = np.array([float(p["axis_ratio"]) for p in pts])
            xs = np.array([float(p["Omega_over_Omega_p"]) for p in pts])
            nus = np.array([float(p["spin_frequency_Hz"]) for p in pts])
            fs = np.array([float(p["f_l2_counter_Hz"]) for p in pts])
            _, x_cub, nu_cub, _, x_lin, nu_lin, dnu_dx = verify._cubic_onset_from_axis_ratio(ar, xs, nus, fs)
            x_ref = float(sref["Omega_over_Omega_p_onset_l2"])
            nu_ref = float(sref["nu_onset_l2_Hz"])
            u_ref = float(sref["uncertainty_Omega_over_Omega_p_onset_l2"])
            self.assertLessEqual(abs(x_cub - x_ref), 0.00003)
            self.assertLessEqual(abs(nu_cub - nu_ref), 0.02)
            u_calc = abs(x_lin - x_cub) + grid_allowance_x
            self.assertLessEqual(abs(u_calc - u_ref), 0.00003)
            self.assertLess(u_calc, 0.0005)
            self.assertLess(abs(nu_lin - nu_cub) + grid_allowance_x * abs(dnu_dx), 0.2)
            self.assertEqual(f"{x_cub:.3f}", tab1_by_seq[(eos, m_lab)][4])
            self.assertEqual(f"{nu_cub:.0f}", tab1_by_seq[(eos, m_lab)][5])
            self.assertEqual(f"{nu_cub:.0f}", tab2_by_seq[(eos, m_lab)][2])
            self.assertEqual(f"{x_cub:.3f}", tab2_by_seq[(eos, m_lab)][5])

        # l=m=3: 3-point quadratic polynomial in Omega/Omega_p vs bracketing straight line
        s3 = load_onset_scan_l3()
        self.assertEqual(len(s3), 18)
        for (eos, m_lab), sref in seqs.items():
            pts = [r for r in s3 if r["eos"] == eos and float(r["M_nonrot_Msun"]) == m_lab]
            self.assertEqual(len(pts), 3)
            xs = np.array([float(p["Omega_over_Omega_p"]) for p in pts])
            nus = np.array([float(p["spin_frequency_Hz"]) for p in pts])
            fs = np.array([float(p["f_l3_counter_Hz"]) for p in pts])
            pnu = np.polyfit(xs, nus, 2)
            x_q = verify._quadratic_zero_crossing(xs, fs)
            nu_q = float(np.polyval(pnu, x_q))
            x_l = verify._linear_zero_crossing(xs, fs)
            nu_l = float(np.polyval(pnu, x_l))
            dnu_dx = float(np.polyval(np.polyder(pnu), x_q))
            u_calc = abs(x_l - x_q) + grid_allowance_x
            self.assertLess(abs(x_q - float(sref["Omega_over_Omega_p_onset_l3"])), 1e-12)
            self.assertLess(abs(nu_q - float(sref["nu_onset_l3_Hz"])), 1e-10)
            self.assertLess(abs(u_calc - float(sref["uncertainty_Omega_over_Omega_p_onset_l3"])), 1e-12)
            self.assertLess(u_calc, 0.0005)
            self.assertLess(abs(nu_l - nu_q) + grid_allowance_x * abs(dnu_dx), 0.2)
            self.assertEqual(f"{nu_q:.0f}", tab2_by_seq[(eos, m_lab)][3])
            self.assertEqual(f"{x_q:.3f}", tab2_by_seq[(eos, m_lab)][6])

        # l=m=4: 3-point quadratic polynomial in Omega/Omega_p vs bracketing straight line
        s4 = load_onset_scan_l4()
        self.assertEqual(len(s4), 9)
        for (eos, m_lab), oref in on4.items():
            pts = [r for r in s4 if r["eos"] == eos and float(r["M_nonrot_Msun"]) == m_lab]
            self.assertEqual(len(pts), 3)
            xs = np.array([float(p["Omega_over_Omega_p"]) for p in pts])
            nus = np.array([float(p["spin_frequency_Hz"]) for p in pts])
            fs = np.array([float(p["f_l4_counter_Hz"]) for p in pts])
            pnu = np.polyfit(xs, nus, 2)
            x_q = verify._quadratic_zero_crossing(xs, fs)
            nu_q = float(np.polyval(pnu, x_q))
            x_l = verify._linear_zero_crossing(xs, fs)
            nu_l = float(np.polyval(pnu, x_l))
            dnu_dx = float(np.polyval(np.polyder(pnu), x_q))
            u_calc = abs(x_l - x_q) + grid_allowance_x
            self.assertLess(abs(x_q - float(oref["Omega_over_Omega_p_onset"])), 1e-12)
            self.assertLess(abs(nu_q - float(oref["spin_frequency_onset_Hz"])), 1e-10)
            self.assertLess(abs(u_calc - float(oref["uncertainty_Omega_over_Omega_p"])), 1e-12)
            self.assertLess(u_calc, 0.0005)
            self.assertLess(abs(nu_l - nu_q) + grid_allowance_x * abs(dnu_dx), 0.2)
            self.assertEqual(f"{nu_q:.0f}", tab2_by_seq[(eos, m_lab)][4])
            self.assertEqual(f"{x_q:.3f}", tab2_by_seq[(eos, m_lab)][7])

        # Coarser l=m=2 curve scan (22 rows, used only for Figure 1)
        self.assertEqual(len(load_onset_scan_l2()), 22)

    def test_apr4_adjusted_parameters_and_fig2_moments_of_inertia(self):
        """Verify the 3 adjusted APR4 EOS parameters and all 18 Fig. 2 moments of inertia."""
        apr4_adj = {r["parameter"]: r for r in load_apr4_adjusted_parameters()}
        self.assertEqual(set(apr4_adj), {"K_0", "log10_p_1", "Gamma_2"})
        self.assertAlmostEqual(float(apr4_adj["K_0"]["adjusted_value"]), 7.391613e-8, places=13)
        self.assertAlmostEqual(float(apr4_adj["K_0"]["published_value"]), 3.99874e-8, places=13)
        self.assertAlmostEqual(float(apr4_adj["log10_p_1"]["adjusted_value"]), 34.211827, places=6)
        self.assertAlmostEqual(float(apr4_adj["log10_p_1"]["published_value"]), 34.269, places=6)
        self.assertAlmostEqual(float(apr4_adj["Gamma_2"]["adjusted_value"]), 3.622576, places=6)
        self.assertAlmostEqual(float(apr4_adj["Gamma_2"]["published_value"]), 3.445, places=6)

        growing = [r for r in load_table_a1() if float(r["gamma_l2_counter_per_s"]) > 0.0]
        self.assertEqual(len(growing), 18)
        for r in growing:
            self.assertTrue(r["I_1e45_g_cm2"].strip())
            self.assertGreater(float(r["I_1e45_g_cm2"]), 1.0)

    def test_frequency_uncertainties_paper_claims(self):
        """Check all 153 frequency uncertainties against the paper's stated bounds (Sec. II F)."""
        rows = load_frequency_uncertainties()
        self.assertEqual(len(rows), 153)
        rot = [float(r["uncertainty_f_Hz"]) for r in rows if float(r["Omega_over_Omega_p"]) > 0.0]
        self.assertEqual(len(rot), 135)
        self.assertLess(max(rot), 1.0)

        low_l2 = [r for r in rows if int(r["ell"]) == 2 and abs(float(r["f_Hz"])) < 70.0]
        self.assertEqual(len(low_l2), 12)
        ufs = [float(r["uncertainty_f_Hz"]) for r in low_l2]
        self.assertGreaterEqual(min(ufs), 0.005)
        self.assertLessEqual(max(ufs), 0.025)
        five_rels = [5.0 * float(r["rel_uncertainty_f_pct"]) for r in low_l2]
        self.assertLessEqual(max(five_rels), 0.3)
        worst = max(low_l2, key=lambda r: 5.0 * float(r["rel_uncertainty_f_pct"]))
        self.assertEqual(f"{abs(float(worst['f_Hz'])):.1f}", "26.5")
        self.assertEqual(f"{float(worst['uncertainty_f_Hz']):.3f}", "0.015")

    def test_nonrotating_one_dimensional_agreement(self):
        """Check nonrotating 1D comparison: all 12 frequencies < 0.03%, rates to 0.054% (l=2) and 0.25% (l=3)."""
        rows = load_tests_nonrotating_one_dimensional()
        self.assertEqual(len(rows), 12)
        f_diffs = [abs(float(r["f_rel_diff_pct"])) for r in rows if r["f_1d_Hz"].strip()]
        self.assertEqual(len(f_diffs), 12)
        self.assertLess(max(f_diffs), 0.03)
        g2 = [abs(float(r["gamma_rel_diff_pct"])) for r in rows if int(r["ell"]) == 2]
        g3 = [abs(float(r["gamma_rel_diff_pct"])) for r in rows if int(r["ell"]) == 3]
        self.assertEqual(len(g2), 6)
        self.assertEqual(len(g3), 6)
        self.assertAlmostEqual(max(g2), 0.054, places=3)
        self.assertAlmostEqual(max(g3), 0.25, places=2)

    def test_onset_t_over_w_published_formula_morsink_1999(self):
        """Morsink et al. (1999) l=m=2 onset T/|W| formula lies 14--22% below ours in all 6 sequences."""
        rows = load_onset_t_over_w_published_formula()
        tw = {(r["eos"], float(r["M_nonrot_label_Msun"])): r for r in load_onset_t_over_w()}
        self.assertEqual(len(rows), 6)
        below_pcts = []
        for r in rows:
            key = (r["eos"], float(r["M_nonrot_label_Msun"]))
            m_on = float(r["M_onset_l2_Msun"])
            m_max = float(r["M_max_nonrot_Msun"])
            formula_calc = verify.eval_morsink_1999_onset_t_over_w(m_on, m_max)
            tw_form = float(r["T_over_W_onset_l2_formula"])
            tw_ours = float(r["T_over_W_onset_l2_ours"])
            rel_pct = float(r["rel_diff_pct"])
            self.assertAlmostEqual(tw_form, formula_calc, places=15)
            self.assertAlmostEqual(tw_ours, float(tw[key]["T_over_W_onset_l2"]), places=15)
            self.assertGreater(tw_ours, tw_form)
            self.assertAlmostEqual(rel_pct, 100.0 * (tw_form - tw_ours) / tw_ours, places=12)
            below_pcts.append(-rel_pct)
        self.assertEqual(round(min(below_pcts)), 14)
        self.assertEqual(round(max(below_pcts)), 22)
        self.assertTrue(all(14.0 <= b <= 22.0 for b in below_pcts))

    def test_fixed_spacetime_published_formulas_no_sign_change(self):
        """Doneva et al. (2013) and Doneva & Kokkotas (2015) l=m=2 formulas show no sign change in all 6 sequences."""
        rows = load_fixed_spacetime_published_formulas()
        self.assertEqual(len(rows), 48)
        for col in (
            "f_l2_counter_doneva2013_eq29_nuK_Hz",
            "f_l2_counter_doneva2013_exact_nu_max_Hz",
            "f_l2_counter_doneva2015_Hz",
        ):
            vals = [float(r[col]) for r in rows]
            self.assertTrue(all(v > 0.0 for v in vals), f"Found non-positive frequency in {col}")

    def test_fixed_spacetime_second_modes_table4_and_26pct(self):
        """Verify second fixed-spacetime modes match Table IV, exact time ratios, and about 26% max change at 1.8 Msun."""
        rows = load_fixed_spacetime_second_modes()
        self.assertEqual(len(rows), 4)
        tab4_cells, _ = tables.build_table4()
        tab4_by_seq = {}
        cur_eos = ""
        for row in tab4_cells:
            if row[0]:
                cur_eos = row[0]
            m_lab = 1.8 if float(row[1]) > 1.6 else 1.4
            tab4_by_seq[(cur_eos, m_lab)] = row
        for r in rows:
            eos, m_lab = r["eos"], float(r["M_nonrot_Msun"])
            tau_gr = float(r["tau_full_GR_s"])
            tau_p = float(r["tau_primary_mode_s"])
            rat_p = float(r["tau_ratio_primary_fixed_over_full_GR"])
            tau2 = float(r["tau_second_mode_s"])
            rat2 = float(r["tau_ratio_second_mode_fixed_over_full_GR"])
            self.assertAlmostEqual(tau_p / tau_gr, rat_p, places=12)
            self.assertAlmostEqual(tau2 / tau_gr, rat2, places=12)
            self.assertAlmostEqual(100.0 * (rat2 - rat_p) / rat_p, float(r["ratio_change_second_vs_primary_pct"]), places=11)
            if m_lab == 1.4:
                t4 = tab4_by_seq[(eos, m_lab)]
                f2 = float(r["f_second_mode_Hz"])
                num2, unit2 = tables._tau_parts_table2(tau2)
                self.assertIn(f"({tables._fmt_signed_math(f2, 1)})", t4[7])
                self.assertIn(f"({num2})~{unit2}", t4[9])
                self.assertIn(f"({tables._fmt_ratio_table4(rat2)})", t4[10])
            else:
                chg_pct = abs(float(r["ratio_change_second_vs_primary_pct"]))
                self.assertLess(chg_pct, 26.5)
        nuc18 = [r for r in rows if r["eos"] == "Nucleonic RMF" and float(r["M_nonrot_Msun"]) == 1.8][0]
        self.assertEqual(round(abs(float(nuc18["ratio_change_second_vs_primary_pct"]))), 26)
        self.assertAlmostEqual(float(nuc18["ratio_change_second_vs_primary_pct"]), 26.2316756885, places=6)

    def test_table_comparison_chi0p57_calibration_spin(self):
        """Verify the APR4 calibration spin frequency at chi = 0.57 (ref 1165.9 Hz, ours 1166.0 Hz)."""
        rows = load_table_comparison_chi0p57()
        self.assertEqual(len(rows), 1)
        r = rows[0]
        self.assertAlmostEqual(float(r["chi"]), 0.57, places=6)
        self.assertEqual(f"{float(r['spin_frequency_ref_Hz']):.1f}", "1165.9")
        self.assertEqual(f"{float(r['spin_frequency_this_work_Hz']):.1f}", "1166.0")
        self.assertLess(abs(float(r["spin_rel_diff_pct"])), 0.05)

    def test_two_ways_thirteen_comparisons_sec_2f(self):
        """Sec. II F: 0.2-0.4% for six rates with |f| = 308-2959 Hz, 1.0-2.0% for seven with |f| = 131-249 Hz."""
        rows = load_tests_two_ways()
        self.assertEqual(len(rows), 13)
        self.assertEqual(list(rows[0].keys())[-1], "abs_f_Hz")
        hi = [r for r in rows if float(r["abs_f_Hz"]) >= 300.0]
        lo = [r for r in rows if float(r["abs_f_Hz"]) < 300.0]
        self.assertEqual((len(hi), len(lo)), (6, 7))
        self.assertEqual(
            (f"{min(abs(float(r['rel_diff_pct'])) for r in hi):.1f}", f"{max(abs(float(r['rel_diff_pct'])) for r in hi):.1f}"),
            ("0.2", "0.4"),
        )
        self.assertEqual(
            (f"{min(abs(float(r['rel_diff_pct'])) for r in lo):.1f}", f"{max(abs(float(r['rel_diff_pct'])) for r in lo):.1f}"),
            ("1.0", "2.0"),
        )
        self.assertEqual((f"{min(float(r['abs_f_Hz']) for r in hi):.0f}", f"{max(float(r['abs_f_Hz']) for r in hi):.0f}"), ("308", "2959"))
        self.assertEqual((f"{min(float(r['abs_f_Hz']) for r in lo):.0f}", f"{max(float(r['abs_f_Hz']) for r in lo):.0f}"), ("131", "249"))
        # the largest difference, unrounded: nucleonic RMF, 1.8 Msun, Omega/Omega_p = 0.81865
        worst = max(rows, key=lambda r: abs(float(r["rel_diff_pct"])))
        self.assertEqual((worst["eos"], worst["M_nonrot_label_Msun"]), ("Nucleonic RMF", "1.8"))
        self.assertAlmostEqual(abs(float(worst["rel_diff_pct"])), 2.0044, places=4)

    def test_energy_balance_uncertainties_contain_largest_difference(self):
        """Table A1: the eleven energy-balance rates without note b are uncertain by 2.0-2.3%, Table III by 2.0%."""
        a1 = load_table_a1()
        eleven = [
            r
            for r in a1
            if r["method_l2_counter"] == "energy_balance" and r["dissipation_limit_l2_counter"] == "extrapolated_to_zero"
        ]
        self.assertEqual(len(eleven), 11)
        self.assertEqual(
            [f"{float(r['rel_uncertainty_l2_counter_pct']):.1f}" for r in eleven],
            ["2.0", "2.0", "2.1", "2.1", "2.2", "2.0", "2.0", "2.0", "2.1", "2.2", "2.3"],
        )
        two_max = max(abs(float(r["rel_diff_pct"])) for r in load_tests_two_ways())
        for r in eleven:
            self.assertGreaterEqual(float(r["rel_uncertainty_l2_counter_pct"]), two_max)
        allv = [
            float(r[c])
            for r in a1
            for c in ("rel_uncertainty_l2_counter_pct", "rel_uncertainty_l2_co_pct", "rel_uncertainty_l3_counter_pct")
        ]
        self.assertEqual(len(allv), 144)
        self.assertEqual(sum(v <= 2.3 for v in allv), 138)
        self.assertEqual([f"{v:.1f}" for v in sorted(v for v in allv if v > 2.3)][:3], ["2.9", "3.4", "4.7"])
        cmp_rows = {r["chi"]: r for r in load_comparison()}
        for chi in ("0.55", "0.58"):
            self.assertEqual(cmp_rows[chi]["method_this_work"], "energy_balance")
            self.assertGreaterEqual(float(cmp_rows[chi]["rel_uncertainty_this_work_pct"]), two_max)
        # Table III prints 208(4) d and 118(2) d
        self.assertEqual(round(float(cmp_rows["0.55"]["tau_this_work_uncertainty_s"]) / 86400.0), 4)
        self.assertEqual(round(float(cmp_rows["0.58"]["tau_this_work_uncertainty_s"]) / 86400.0), 2)

    def test_setting_one_uncertainty_back_is_detected(self):
        """Setting one of the eleven uncertainties back to its value of version 1.1.0 must fail the tests and the tables."""
        old_values = {0: "1.3773716874985382", 5: "1.3499058382058748", 10: "1.6765246888788738"}
        rows = load_table_a1()
        eleven_idx = [
            i
            for i, r in enumerate(rows)
            if r["method_l2_counter"] == "energy_balance" and r["dissipation_limit_l2_counter"] == "extrapolated_to_zero"
        ]
        self.assertEqual(len(eleven_idx), 11)
        for k, old in old_values.items():
            mutated = [dict(r) for r in rows]
            mutated[eleven_idx[k]]["rel_uncertainty_l2_counter_pct"] = old
            with mock.patch.object(verify, "load_table_a1", return_value=mutated):
                with self.assertRaises(ValueError) as ctx:
                    verify.verify_supplementary_datasets()
                self.assertIn("smaller than the largest difference", str(ctx.exception))
            with tempfile.TemporaryDirectory() as tmp:
                out_tab = Path(tmp) / "tables"
                with mock.patch.object(tables, "load_table_a1", return_value=mutated):
                    tables.generate_all(out_tab)
                with self.assertRaises(ValueError) as ctx:
                    verify.verify_tables(out_tab)
                self.assertIn("Cell mismatch in tableA1", str(ctx.exception))

    def test_fixed_spacetime_smallest_frequency_27p9_hz(self):
        """Sec. IV B: the smallest l=m=2 frequency, 27.9 Hz (SLy4, 1.8 Msun, 0.99), changes by < 0.1 Hz with grid and dissipation."""
        rows = load_test_fixed_spacetime_grids()
        self.assertEqual(len(rows), 8)
        self.assertEqual(sorted({(r["eos"], r["M_nonrot_Msun"]) for r in rows}), [
            ("Hyperonic RMF", "1.4"), ("Nucleonic RMF", "1.4"), ("SLy4", "1.4"), ("SLy4", "1.8")])
        l2 = [r for r in rows if r["ell"] == "2"]
        small = min(l2, key=lambda r: float(r["f_grid_3120x24_Hz"]))
        self.assertEqual((small["eos"], small["M_nonrot_Msun"]), ("SLy4", "1.8"))
        self.assertEqual(f"{float(small['f_grid_3120x24_Hz']):.1f}", "27.9")
        f0 = float(small["f_grid_3120x24_Hz"])
        cols = ("f_grid_3999x32_Hz", "f_dissipation_0p5_Hz", "f_dissipation_1p0_Hz", "f_dissipation_2p0_Hz")
        self.assertLess(max(abs(float(small[c]) - f0) for c in cols), 0.1)
        self.assertAlmostEqual(max(abs(float(small[c]) - f0) for c in cols), 0.0693, places=3)
        second = [r for r in rows if r["fixed_spacetime_mode"] == "second"]
        self.assertEqual({(r["eos"], r["M_nonrot_Msun"], r["ell"]) for r in second}, {("Nucleonic RMF", "1.4", "3"), ("Hyperonic RMF", "1.4", "3")})

    def test_interpolators_reproduce_polynomials(self):
        x = np.array([0.0, 0.2, 0.5, 0.8, 1.0])
        # Cubic spline reproduces any cubic polynomial exactly
        y_cubic = 2.0 * x**3 - 1.5 * x**2 + 0.7 * x + 1.0
        xq = np.linspace(0.0, 1.0, 41)
        np.testing.assert_allclose(interp.cubic_spline_not_a_knot(x, y_cubic, xq), 2.0 * xq**3 - 1.5 * xq**2 + 0.7 * xq + 1.0, atol=1e-13)
        # PCHIP preserves monotonicity and reproduces linear functions exactly
        y_lin = 3.0 * x - 1.2
        np.testing.assert_allclose(interp.pchip_interpolate(x, y_lin, xq), 3.0 * xq - 1.2, atol=1e-13)
        y_step = np.array([0.0, 0.0, 0.5, 1.0, 1.0])
        yq = interp.pchip_interpolate(x, y_step, xq)
        self.assertTrue(np.all(np.diff(yq) >= -1e-14))


if __name__ == "__main__":
    unittest.main()
