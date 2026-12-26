"""Unit tests for data integrity, interpolation, tables, and figure reproduction."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import numpy as np

from reproduction import figures, interp, tables, verify
from reproduction.data import load_fixed_spacetime, load_quadrupole, load_sequences, load_table_a1


class ReproductionTests(unittest.TestCase):
    def test_input_manifest(self):
        n = verify.verify_inputs()
        self.assertGreaterEqual(n, 20)

    def test_eos_continuity_and_l4(self):
        res = verify.verify_eos_and_l4()
        self.assertLess(res["eos_max_pressure_rel_jump"], 1e-11)
        self.assertEqual(res["l4_models"], 9)
        self.assertEqual(res["l4_onsets"], 3)

    def test_tables_match_reference_cells(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_tab = Path(tmp) / "tables"
            tables.generate_all(out_tab)
            counts = verify.verify_tables(out_tab)
            self.assertEqual(counts, {"table1": 42, "table2": 60, "table3": 36, "tableA1": 624})
            self.assertEqual(sum(counts.values()), 762)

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
