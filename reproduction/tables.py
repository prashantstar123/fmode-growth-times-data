"""Generate LaTeX table rows for Tables I, II, III, IV, A1, and A2 purely from data/."""
from __future__ import annotations

from pathlib import Path

from .data import (
    load_comparison,
    load_fixed_spacetime_l3,
    load_l4,
    load_onset_t_over_w,
    load_sequences,
    load_table_a1,
)

SEC_PER_YEAR = 3.15576e7
TABLE_NAMES = ("table1", "table2", "table3", "table4", "tableA1", "tableA2")


def _tau_parts_table2(tau_s: float) -> tuple[str, str]:
    """Return (formatted_number, unit) for growth times in Tables II and IV (two sig figs)."""
    if tau_s < 120.0 * 60.0:
        val, unit = tau_s / 60.0, "min"
    elif tau_s < 48.0 * 3600.0:
        val, unit = tau_s / 3600.0, "h"
    elif tau_s < 365.0 * 86400.0:
        val, unit = tau_s / 86400.0, "d"
    else:
        val, unit = tau_s / SEC_PER_YEAR, "yr"
    num = f"{val:.1f}" if val < 9.95 else f"{val:.0f}"
    return num, unit


def _fmt_tau_table2(tau_s: float) -> str:
    """Format growth time in Tables II and IV to two significant figures with unit."""
    num, unit = _tau_parts_table2(tau_s)
    return f"{num}~{unit}"


def _fmt_ratio_table4(ratio: float) -> str:
    """Format fixed-spacetime to full-GR growth-time ratio in Table IV."""
    if ratio < 9.95:
        return f"{ratio:.1f}"
    if ratio < 100.0:
        return f"{ratio:.0f}"
    return f"{round(ratio, -2):.0f}"


def _fmt_tau_table3(tau_ref_s: float, tau_our_s: float, dtau_our_s: float) -> tuple[str, str]:
    """Format damping/growth times in Table III to three significant figures with last-digit uncertainty."""
    if tau_ref_s < 60.0:
        div, unit = 1.0, "s"
    elif tau_ref_s < 3600.0:
        div, unit = 60.0, "min"
    elif tau_ref_s < 3.0 * 86400.0:
        div, unit = 3600.0, "h"
    else:
        div, unit = 86400.0, "d"
    v_ref = tau_ref_s / div
    v_our = tau_our_s / div
    du = dtau_our_s / div
    if v_ref < 1.0:
        nd = 3
    elif v_ref < 10.0:
        nd = 2
    elif v_ref < 100.0:
        nd = 1
    else:
        nd = 0
    s_ref = f"{v_ref:.{nd}f}~{unit}"
    udig = int(round(du * (10 ** nd)))
    if udig >= 1:
        s_our = f"{v_our:.{nd}f}({udig})~{unit}"
    else:
        s_our = f"{v_our:.{nd}f}~{unit}"
    return s_ref, s_our


def _fmt_signed_freq_t3(val: float, integer: bool = False) -> str:
    if integer:
        return f"{val:.0f}"
    if val < 0.0:
        return f"$-{abs(val):.1f}$"
    return f"{val:.1f}"


def _fmt_signed_math(val: float, nd: int = 1) -> str:
    if val < 0.0:
        return f"$-{abs(val):.{nd}f}$"
    return f"{val:.{nd}f}"


def _fmt_gamma_a1(g: float) -> str:
    """Format signed rate in Tables A1 and A2: three significant digits, a(n) = a x 10^n below 0.1."""
    a = abs(g)
    s = "-" if g < 0.0 else "+"
    if a >= 0.1:
        return f"${s}{f'{a:#.3g}'.rstrip('.')}$"
    e = 0
    while a < 1.0:
        a *= 10.0
        e -= 1
    if round(a, 2) >= 10.0:
        a /= 10.0
        e += 1
    return rf"${s}{a:.2f}({e})$"


def _fmt_pct_a1(pct: float) -> str:
    """Format relative uncertainty percentage in Tables A1 and A2."""
    if pct >= 9.95:
        return f"{pct:.0f}"
    if pct >= 0.095:
        return f"{pct:.1f}"
    return f"{pct:.2f}"


def build_table1() -> tuple[list[list[str]], str]:
    seqs = load_sequences()
    cells: list[list[str]] = []
    lines: list[str] = []
    for r in seqs:
        m_lab = float(r["M_nonrot_label_Msun"])
        row = [
            r["eos"] if m_lab == 1.8 else "",
            f"{float(r['M_nonrot_Msun']):.2f}",
            f"{float(r['M_b_Msun']):.3f}",
            f"{float(r['R_nonrot_km']):.2f}",
            f"{float(r['Omega_over_Omega_p_onset_l2']):.3f}",
            f"{float(r['nu_onset_l2_Hz']):.0f}",
            f"{float(r['nu_max_Hz']):.0f}",
        ]
        cells.append(row)
        lines.append(" & ".join(row) + r" \\")
    return cells, "\n".join(lines) + "\n"


def build_table2() -> tuple[list[list[str]], str]:
    seqs = load_sequences()
    a1 = load_table_a1()
    l4_rows, on4_rows = load_l4()
    at_099 = {
        (r["eos"], float(r["M_nonrot_Msun"])): r
        for r in a1
        if float(r["Omega_over_Omega_p"]) > 0.985
    }
    l4_at_099 = {
        (r["eos"], float(r["M_nonrot_Msun"])): r
        for r in l4_rows
        if float(r["Omega_over_Omega_p"]) > 0.985
    }
    on4_by_key = {
        (r["eos"], float(r["M_nonrot_Msun"])): r
        for r in on4_rows
    }
    dots = r"\ldots"
    cells: list[list[str]] = []
    lines: list[str] = []
    for r in seqs:
        eos = r["eos"]
        m_lab = float(r["M_nonrot_label_Msun"])
        m99 = at_099[(eos, m_lab)]
        f2 = float(m99["f_l2_counter_Hz"])
        f3 = float(m99["f_l3_counter_Hz"])
        tau2 = 1.0 / abs(float(m99["gamma_l2_counter_per_s"]))
        tau3 = 1.0 / abs(float(m99["gamma_l3_counter_per_s"]))

        on4 = on4_by_key.get((eos, m_lab))
        m99_l4 = l4_at_099.get((eos, m_lab))
        if on4 is not None and m99_l4 is not None:
            nu4 = f"{float(on4['spin_frequency_onset_Hz']):.0f}"
            x4 = f"{float(on4['Omega_over_Omega_p_onset']):.3f}"
            f4 = _fmt_signed_math(float(m99_l4["f_l4_counter_Hz"]), 1)
            tau4 = _fmt_tau_table2(1.0 / abs(float(m99_l4["gamma_l4_counter_per_s"])))
        else:
            nu4 = x4 = f4 = tau4 = dots

        row = [
            eos if m_lab == 1.8 else "",
            f"{float(r['M_nonrot_Msun']):.2f}",
            f"{float(r['nu_onset_l2_Hz']):.0f}",
            f"{float(r['nu_onset_l3_Hz']):.0f}",
            nu4,
            f"{float(r['Omega_over_Omega_p_onset_l2']):.3f}",
            f"{float(r['Omega_over_Omega_p_onset_l3']):.3f}",
            x4,
            _fmt_signed_math(f2, 1),
            _fmt_signed_math(f3, 1),
            f4,
            _fmt_tau_table2(tau2),
            _fmt_tau_table2(tau3),
            tau4,
        ]
        cells.append(row)
        lines.append(" & ".join(row) + r" \\")
    return cells, "\n".join(lines) + "\n"


def build_table3() -> tuple[list[list[str]], str]:
    rows = load_comparison()
    cells: list[list[str]] = []
    lines: list[str] = []
    for r in rows:
        chi = float(r["chi"])
        is_zero = chi == 0.0
        nu_ref = "0" if is_zero else f"{float(r['spin_frequency_ref_Hz']):.1f}"
        nu_our = "0" if is_zero else f"{float(r['spin_frequency_this_work_Hz']):.1f}"
        s_ref, s_our = _fmt_tau_table3(
            float(r["tau_ref_s"]),
            float(r["tau_this_work_s"]),
            float(r["tau_this_work_uncertainty_s"]),
        )
        rat = f"{float(r['frequency_scaled_tau_ratio']):.2f}" if r["frequency_scaled_tau_ratio"] else r"\ldots"
        row = [
            "0" if is_zero else f"{chi:.2f}",
            nu_ref,
            nu_our,
            _fmt_signed_freq_t3(float(r["f_ref_Hz"]), integer=is_zero),
            _fmt_signed_freq_t3(float(r["f_this_work_Hz"]), integer=False),
            s_ref,
            s_our,
            rat,
        ]
        cells.append(row)
        lines.append(" & ".join(row) + r" \\")
    return cells, "\n".join(lines) + "\n"


def build_table4() -> tuple[list[list[str]], str]:
    seqs = load_sequences()
    tw_by_key = {
        (r["eos"], float(r["M_nonrot_label_Msun"])): r
        for r in load_onset_t_over_w()
    }
    fs_by_key = {
        (r["eos"], float(r["M_nonrot_label_Msun"])): r
        for r in load_fixed_spacetime_l3()
    }
    cells: list[list[str]] = []
    lines: list[str] = []
    for r in seqs:
        eos = r["eos"]
        m_lab = float(r["M_nonrot_label_Msun"])
        tw = tw_by_key[(eos, m_lab)]
        fs = fs_by_key[(eos, m_lab)]
        f_fs = float(fs["f_0p99_fixed_spacetime_Hz"])
        tau_gr = float(fs["tau_0p99_full_GR_s"])
        tau_fs = float(fs["tau_0p99_fixed_spacetime_s"])
        f_fs_str = _fmt_signed_math(f_fs, 1)
        num_fs, unit_fs = _tau_parts_table2(tau_fs)
        tau_fs_str = f"{num_fs}~{unit_fs}"
        ratio_str = _fmt_ratio_table4(tau_fs / tau_gr)
        if fs["tau_0p99_fixed_spacetime_second_mode_s"]:
            f_fs2 = float(fs["f_0p99_fixed_spacetime_second_mode_Hz"])
            tau_fs2 = float(fs["tau_0p99_fixed_spacetime_second_mode_s"])
            f_fs_str += f" ({_fmt_signed_math(f_fs2, 1)})"
            num_fs2, unit_fs2 = _tau_parts_table2(tau_fs2)
            if unit_fs2 == unit_fs:
                tau_fs_str = f"{num_fs} ({num_fs2})~{unit_fs}"
            else:
                tau_fs_str = f"{num_fs}~{unit_fs} ({num_fs2}~{unit_fs2})"
            ratio_str += f" ({_fmt_ratio_table4(tau_fs2 / tau_gr)})"
        row = [
            eos if m_lab == 1.8 else "",
            f"{float(r['M_nonrot_Msun']):.2f}",
            f"{float(tw['T_over_W_onset_l2']):.4f}",
            f"{float(tw['T_over_W_onset_l3']):.4f}",
            f"{float(tw['T_over_W_at_0p99']):.4f}",
            f"{float(fs['Omega_over_Omega_p_onset_l3_full_GR']):.3f}",
            f"{float(fs['Omega_over_Omega_p_onset_l3_fixed_spacetime']):.3f}",
            f_fs_str,
            _fmt_tau_table2(tau_gr),
            tau_fs_str,
            ratio_str,
        ]
        cells.append(row)
        lines.append(" & ".join(row) + r" \\")
    return cells, "\n".join(lines) + "\n"


def build_table_a1() -> tuple[list[list[str]], str]:
    rows = load_table_a1()
    cells: list[list[str]] = []
    lines: list[str] = []
    cur_seq: tuple[str, str] | None = None
    seq_count = 0
    for r in rows:
        key = (r["eos"], r["M_nonrot_Msun"])
        if key != cur_seq:
            if cur_seq is not None:
                lines.append(r"\hline")
            cur_seq = key
            seq_count += 1
            lines.append(rf"\multicolumn{{13}}{{l}}{{{r['eos']}, ${float(r['M_nonrot_Msun']):.1f}\,M_\odot$}} \\")
        x = float(r["Omega_over_Omega_p"])
        is_zero = x == 0.0
        g2c = _fmt_gamma_a1(float(r["gamma_l2_counter_per_s"]))
        if r["method_l2_counter"] == "energy_balance":
            g2c += r"\rlap{\footnotemark[3]}"
        d2c = _fmt_pct_a1(float(r["rel_uncertainty_l2_counter_pct"]))
        if r["dissipation_limit_l2_counter"] != "extrapolated_to_zero":
            d2c += r"\rlap{\footnotemark[2]}"

        row = [
            "0" if is_zero else f"{x:.3f}",
            "0" if is_zero else f"{float(r['spin_frequency_Hz']):.0f}",
            f"{float(r['M_Msun']):.3f}",
            f"{float(r['R_e_km']):.2f}",
            f"${float(r['f_l2_counter_Hz']):.1f}$",
            g2c,
            d2c,
            f"${float(r['f_l2_co_Hz']):.1f}$",
            _fmt_gamma_a1(float(r["gamma_l2_co_per_s"])),
            _fmt_pct_a1(float(r["rel_uncertainty_l2_co_pct"])),
            f"${float(r['f_l3_counter_Hz']):.1f}$",
            _fmt_gamma_a1(float(r["gamma_l3_counter_per_s"])),
            _fmt_pct_a1(float(r["rel_uncertainty_l3_counter_pct"])),
        ]
        cells.append(row)
        lines.append(" & ".join(row) + r" \\")
    if seq_count != 6 or len(cells) != 48:
        raise ValueError(f"Expected 6 sequences / 48 rows, got {seq_count} / {len(cells)}")
    return cells, "\n".join(lines) + "\n"


def build_table_a2() -> tuple[list[list[str]], str]:
    rows, _ = load_l4()
    cells: list[list[str]] = []
    lines: list[str] = []
    last_eos: str | None = None
    for r in rows:
        eos = r["eos"] if r["eos"] != last_eos else ""
        last_eos = r["eos"]
        row = [
            eos,
            f"{float(r['Omega_over_Omega_p']):.3f}",
            f"{float(r['spin_frequency_Hz']):.0f}",
            f"${float(r['f_l4_counter_Hz']):.1f}$",
            _fmt_gamma_a1(float(r["gamma_l4_counter_per_s"])),
            _fmt_pct_a1(float(r["rel_uncertainty_l4_counter_pct"])),
        ]
        cells.append(row)
        lines.append(" & ".join(row) + r" \\")
    if len(cells) != 9:
        raise ValueError(f"Expected 9 l=m=4 rows, got {len(cells)}")
    return cells, "\n".join(lines) + "\n"


def parse_tex_cells(tex_text: str) -> list[list[str]]:
    """Parse data rows from a LaTeX table body snippet into stripped cell strings."""
    rows: list[list[str]] = []
    for raw in tex_text.splitlines():
        s = raw.strip()
        if not s or s == r"\hline" or s.startswith(r"\multicolumn"):
            continue
        if s.endswith(r"\\"):
            s = s[:-2]
        rows.append([cell.strip() for cell in s.split("&")])
    return rows


def generate_all(out_dir: Path) -> dict[str, list[list[str]]]:
    out_dir.mkdir(parents=True, exist_ok=True)
    builders = (
        ("table1", build_table1),
        ("table2", build_table2),
        ("table3", build_table3),
        ("table4", build_table4),
        ("tableA1", build_table_a1),
        ("tableA2", build_table_a2),
    )
    all_cells: dict[str, list[list[str]]] = {}
    for name, fn in builders:
        cells, text = fn()
        (out_dir / f"{name}.tex").write_text(text, encoding="utf-8")
        all_cells[name] = cells
    return all_cells
