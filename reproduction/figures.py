"""Render Figures 1-5 and A1 from data/ and export their plotted numbers."""
from __future__ import annotations

import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import ConnectionPatch, Rectangle
from matplotlib.ticker import (
    AutoMinorLocator,
    FixedFormatter,
    FixedLocator,
    LogLocator,
    MultipleLocator,
    NullFormatter,
)
import numpy as np

from .data import (
    EOS_ORDER,
    FIGURE_STEMS,
    MASS_ORDER,
    SEQUENCE_ORDER,
    load_3d_frequency_table,
    load_3d_waveform,
    load_fixed_spacetime,
    load_onset_scan_l2,
    load_quadrupole,
    load_sequences,
    load_table_a1,
)
from .interp import cubic_spline_not_a_knot, pchip_interpolate

SEC_PER_YEAR = 3.15576e7
MS_PER_MSUN = 4.925490947e-3


def _write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.12g}" if isinstance(v, float) else v) for k, v in r.items()})


def _group_by_sequence(rows: list[dict[str, str]]) -> dict[tuple[str, float], list[dict[str, str]]]:
    grouped: dict[tuple[str, float], list[dict[str, str]]] = {}
    for r in rows:
        key = (r["eos"], float(r["M_nonrot_Msun"]))
        grouped.setdefault(key, []).append(r)
    for vals in grouped.values():
        vals.sort(key=lambda r: float(r["Omega_over_Omega_p"]))
    return grouped


def render_figure1(out_dir: Path) -> None:
    """Figure 1: damping and growth rates of the counter-rotating l=m=2 f-mode."""
    a1 = _group_by_sequence(load_table_a1())
    seqs = {(r["eos"], float(r["M_nonrot_label_Msun"])): r for r in load_sequences()}
    scans = _group_by_sequence(load_onset_scan_l2())

    sty = {
        1.8: dict(col="#0b5394", mk="o", ls="-", ms=5.6),
        1.4: dict(col="#b45309", mk="s", ls=(0, (4, 2)), ms=5.2),
    }
    dot = (0, (1, 1.6))

    rc = {
        "font.size": 12,
        "font.family": "serif",
        "mathtext.fontset": "dejavuserif",
        "axes.linewidth": 1.0,
    }
    csv_rows: list[dict[str, object]] = []
    with plt.rc_context(rc):
        fig, axs = plt.subplots(1, 3, figsize=(8, 6), sharey=True)
        for ax, eos in zip(axs, EOS_ORDER):
            for m_label in MASS_ORDER:
                q_ = sty[m_label]
                col, mk, ls, ms = q_["col"], q_["mk"], q_["ls"], q_["ms"]
                rows = a1[(eos, m_label)]
                x = np.array([float(r["Omega_over_Omega_p"]) for r in rows], dtype=float)
                f = np.array([float(r["f_l2_counter_Hz"]) for r in rows], dtype=float)
                g = np.array([float(r["gamma_l2_counter_per_s"]) for r in rows], dtype=float)
                rate = np.abs(g)
                grow = g > 0.0
                if not (np.all(np.sign(g) == -np.sign(f)) and grow.sum() == 3):
                    raise ValueError(f"Unexpected sign or growth count for {eos} {m_label}")

                xon = float(seqs[(eos, m_label)]["Omega_over_Omega_p_onset_l2"])
                if not (x[~grow].max() < xon < x[grow].min()):
                    raise ValueError(f"Onset outside damped/growing bracket for {eos} {m_label}")

                fx = dict(zip(x, f))
                fx[xon] = 0.0
                for q in scans.get((eos, m_label), []):
                    qx = float(q["Omega_over_Omega_p"])
                    if min(abs(qx - a) for a in fx) > 0.012:
                        fx[qx] = float(q["f_l2_counter_Hz"])
                xs_all = np.array(sorted(fx), dtype=float)
                fs_all = np.array([fx[a] for a in xs_all], dtype=float)
                ln_k = np.log(rate / np.abs(f) ** 5)

                ax.plot([xon, xon], [1.5e-11, 2e2], ls=dot, lw=1.3, color=col, zorder=1)
                for a, b in ((x[~grow].min(), x[~grow].max()), (x[grow].min(), x[grow].max())):
                    t = np.linspace(a, b, 600)
                    y_curve = np.exp(pchip_interpolate(x, ln_k, t)) * np.abs(
                        pchip_interpolate(xs_all, fs_all, t)
                    ) ** 5
                    ax.plot(t, y_curve, ls=ls, lw=1.4, color=col, zorder=2)
                ax.plot(
                    x[~grow], rate[~grow], ls="none", marker=mk, ms=ms,
                    mfc="white", mec=col, mew=1.3, zorder=3,
                )
                ax.plot(
                    x[grow], rate[grow], ls="none", marker=mk, ms=ms,
                    mfc=col, mec=col, mew=1.3, zorder=4,
                )

                for xi, fi, ri, gi in zip(x, f, rate, grow):
                    csv_rows.append(
                        dict(
                            eos=eos,
                            M_nonrot_Msun=f"{m_label:.1f}",
                            Omega_over_Omega_p=float(xi),
                            f_l2_counter_Hz=float(fi),
                            rate_per_s=float(ri),
                            regime="growing" if gi else "damped",
                            Omega_over_Omega_p_onset=xon,
                        )
                    )

            ax.set_yscale("log")
            ax.set_xlim(-0.05, 1.05)
            ax.set_ylim(1.5e-11, 1e6)
            ax.xaxis.set_major_locator(MultipleLocator(0.5))
            ax.xaxis.set_minor_locator(AutoMinorLocator(5))
            ax.yaxis.set_major_locator(LogLocator(base=10, numticks=20))
            ax.yaxis.set_minor_locator(
                LogLocator(base=10, subs=np.arange(2, 10) * 0.1, numticks=80)
            )
            ax.yaxis.set_minor_formatter(NullFormatter())
            ax.tick_params(which="major", direction="in", length=6, top=True, right=True)
            ax.tick_params(which="minor", direction="in", length=3, top=True, right=True)
            for v, lab in (
                (60.0, r"$\tau=1$ min"),
                (3600.0, r"$\tau=1$ h"),
                (86400.0, r"$\tau=1$ day"),
                (SEC_PER_YEAR, r"$\tau=1$ yr"),
            ):
                ax.axhline(1.0 / v, color="0.87", lw=0.8, zorder=0)
                ax.text(-0.005, 1.15 / v, lab, color="0.45", fontsize=8.9, ha="left", va="bottom")

            handles, labels = [], []
            for m_label in MASS_ORDER:
                q_ = sty[m_label]
                for face, word in (("white", "damped"), (q_["col"], "growing")):
                    handles.append(
                        Line2D(
                            [], [], color=q_["col"], ls=q_["ls"], lw=1.4,
                            marker=q_["mk"], ms=q_["ms"], mfc=face, mec=q_["col"], mew=1.3,
                        )
                    )
                    labels.append(rf"${m_label}\,M_\odot$, {word}")
                handles.append(Line2D([], [], color=q_["col"], ls=dot, lw=1.3))
                labels.append(rf"${m_label}\,M_\odot$, onset")
            ax.legend(
                handles, labels, loc="upper left", title=eos, title_fontsize=11.5,
                fontsize=8.9, frameon=False, handlelength=2.6, labelspacing=0.2,
                borderaxespad=0.5, handletextpad=0.6, alignment="left",
            )
            ax.set_xlabel(r"$\Omega/\Omega_{\rm p}$", fontsize=13)
        axs[0].set_ylabel(r"damping or growth rate $1/\tau$ (s$^{-1}$)", fontsize=13)
        fig.tight_layout(w_pad=0.5)
        fig.savefig(out_dir / "figure1.pdf", metadata={"CreationDate": None})
        plt.close(fig)

    _write_csv(
        out_dir / "figure1_data.csv",
        [
            "eos",
            "M_nonrot_Msun",
            "Omega_over_Omega_p",
            "f_l2_counter_Hz",
            "rate_per_s",
            "regime",
            "Omega_over_Omega_p_onset",
        ],
        csv_rows,
    )


def _doneva_kokkotas_rate(mass_msun: float, i_1e45: float, abs_f_hz: float) -> float:
    """Published Cowling fit of Doneva and Kokkotas (2015), Eq. (8), Table III (l=m=2)."""
    u = -mass_msun * abs_f_hz / 1.0e3
    return float(i_1e45 * (0.403 * u - 7.64e-2 * u * u) ** 4 / (mass_msun ** 4))


def render_figure2(out_dir: Path) -> None:
    """Figure 2: unstable l=m=2 growth rates versus |f| and Doneva-Kokkotas comparison."""
    rows = load_table_a1()
    growing = [r for r in rows if float(r["gamma_l2_counter_per_s"]) > 0.0]
    if len(growing) != 18:
        raise ValueError(f"Expected 18 growing l=m=2 models, got {len(growing)}")

    points = []
    for r in growing:
        abs_f = abs(float(r["f_l2_counter_Hz"]))
        g = float(r["gamma_l2_counter_per_s"])
        m_val = float(r["M_Msun"])
        i_val = float(r["I_1e45_g_cm2"])
        dk_val = _doneva_kokkotas_rate(m_val, i_val, abs_f)
        points.append(
            dict(
                eos=r["eos"],
                M_nonrot_Msun=r["M_nonrot_Msun"],
                Omega_over_Omega_p=float(r["Omega_over_Omega_p"]),
                abs_f_Hz=abs_f,
                growth_rate_fullgr_per_s=g,
                growth_rate_dk_per_s=dk_val,
            )
        )

    k_med = float(np.median([p["growth_rate_fullgr_per_s"] / (p["abs_f_Hz"] ** 5) for p in points]))
    for p in points:
        p["growth_rate_f5_line_per_s"] = k_med * (p["abs_f_Hz"] ** 5)
        p["K_median_per_s_Hz5"] = k_med

    st = {1.8: ("#0b4f94", "o", "1.8"), 1.4: ("#b5500f", "s", "1.4")}
    rc = {"font.family": "serif", "mathtext.fontset": "dejavuserif", "font.size": 19}
    with plt.rc_context(rc):
        fig, ax = plt.subplots(figsize=(8, 6))
        x0 = 12.0
        for v, lab in (
            (3600.0, r"$\tau=1$ h"),
            (86400.0, r"$\tau=1$ day"),
            (SEC_PER_YEAR, r"$\tau=1$ yr"),
        ):
            ax.plot(
                [x0 if v > 4000.0 else 150.0, 560.0],
                [1.0 / v, 1.0 / v],
                "-", color="0.87", lw=0.8, zorder=0,
            )
            ax.text(505.0, 1.13 / v, lab, color="0.45", fontsize=15, ha="right", va="bottom")

        f_grid = np.logspace(0.9, 3.0, 200)
        ax.plot(f_grid, k_med * (f_grid ** 5), "-", color="0.2", lw=1.8, zorder=2)

        for m_label in MASS_ORDER:
            col, mk, _ = st[m_label]
            sub = [p for p in points if float(p["M_nonrot_Msun"]) == m_label]
            ax.plot(
                [p["abs_f_Hz"] for p in sub],
                [p["growth_rate_fullgr_per_s"] for p in sub],
                mk, ms=9, mfc=col, mec=col, zorder=5,
            )
            ax.plot(
                [p["abs_f_Hz"] for p in sub],
                [p["growth_rate_dk_per_s"] for p in sub],
                "x", ms=9.5, mew=2.2, color=col, zorder=4,
            )

        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xlim(12, 560)
        ax.set_ylim(1e-10, 1e-2)
        handles = [
            Line2D([], [], color=st[m][0], marker=st[m][1], ls="none", ms=9,
                   label=rf"${st[m][2]}\,M_\odot$, full GR")
            for m in MASS_ORDER
        ]
        handles += [
            Line2D([], [], color=st[m][0], marker="x", ls="none", ms=9.5, mew=2.2,
                   label=rf"${st[m][2]}\,M_\odot$, published formula")
            for m in MASS_ORDER
        ]
        handles.append(Line2D([], [], color="0.2", lw=1.8, label=r"$\propto|f|^5$"))
        ax.legend(
            handles=handles, loc="upper left", frameon=False, fontsize=16.5,
            handlelength=1.6, labelspacing=0.3, borderaxespad=0.3, handletextpad=0.6,
        )
        ax.set_xlabel(r"$|f|$ (Hz)")
        ax.set_ylabel(r"growth rate $1/\tau$ (s$^{-1}$)")
        ax.xaxis.set_major_locator(FixedLocator([20, 50, 100, 200, 500]))
        ax.xaxis.set_major_formatter(FixedFormatter(["20", "50", "100", "200", "500"]))
        ax.xaxis.set_minor_locator(LogLocator(base=10, subs=np.arange(1, 10) * 0.1, numticks=50))
        ax.xaxis.set_minor_formatter(NullFormatter())
        ax.yaxis.set_major_locator(LogLocator(base=10, numticks=20))
        ax.yaxis.set_minor_locator(LogLocator(base=10, subs=np.arange(2, 10) * 0.1, numticks=200))
        ax.yaxis.set_minor_formatter(NullFormatter())
        ax.tick_params(which="both", direction="in", top=True, right=True)
        ax.tick_params(which="major", length=7, width=1.1)
        ax.tick_params(which="minor", length=4, width=0.9)
        fig.tight_layout()
        fig.savefig(out_dir / "figure2.pdf", metadata={"CreationDate": None})
        plt.close(fig)

    _write_csv(
        out_dir / "figure2_data.csv",
        [
            "eos",
            "M_nonrot_Msun",
            "Omega_over_Omega_p",
            "abs_f_Hz",
            "growth_rate_fullgr_per_s",
            "growth_rate_dk_per_s",
            "growth_rate_f5_line_per_s",
            "K_median_per_s_Hz5",
        ],
        points,
    )


def render_figure3(out_dir: Path) -> None:
    """Figure 3: quadrupole estimate divided by full GR for power P, energy |E|, and rate 1/tau."""
    rows = load_quadrupole()
    if len(rows) != 48:
        raise ValueError(f"Expected 48 quadrupole rows, got {len(rows)}")

    blue, orange = "#0b4f94", "#b5500f"
    rc = {"font.family": "serif", "mathtext.fontset": "dejavuserif", "font.size": 11.5}
    csv_rows: list[dict[str, object]] = []
    for r in rows:
        grow = float(r["gamma_full_per_s"]) > 0.0
        csv_rows.append(
            dict(
                eos=r["eos"],
                M_nonrot_Msun=r["M_nonrot_Msun"],
                Omega_over_Omega_p=float(r["Omega_over_Omega_p"]),
                regime="growing" if grow else "damped",
                P_quad_over_P_full=float(r["P_quad_over_P_full"]),
                E_quad_over_E_full=float(r["E_quad_over_E_full"]),
                gamma_quad_over_gamma_full=float(r["gamma_quad_over_gamma_full"]),
            )
        )

    panels = (
        ("P_quad_over_P_full", r"Radiated power $P$"),
        ("E_quad_over_E_full", r"Mode energy $|E|$"),
        ("gamma_quad_over_gamma_full", r"Rate $1/\tau=P/(2|E|)$"),
    )
    with plt.rc_context(rc):
        fig, axs = plt.subplots(1, 3, figsize=(8, 6), sharey=True)
        for ax, (col_key, name) in zip(axs, panels):
            ax.axhline(1.0, color="0.2", lw=1.2, zorder=1)
            for d in csv_rows:
                heavy = float(d["M_nonrot_Msun"]) == 1.8
                c, mk = (blue, "o") if heavy else (orange, "s")
                grow = d["regime"] == "growing"
                ax.plot(
                    d["Omega_over_Omega_p"],
                    d[col_key],
                    mk, ms=5.2, mfc=c if grow else "white", mec=c, mew=1.2, zorder=5,
                )
            handles = [
                Line2D(
                    [], [], color=c, marker=mk, ls="none", ms=5.2, mew=1.2,
                    mfc="white" if damped else c,
                    label=rf"${mlab}\,M_\odot$, {'damped' if damped else 'growing'}",
                )
                for mlab, c, mk in (("1.8", blue, "o"), ("1.4", orange, "s"))
                for damped in (True, False)
            ]
            handles.append(Line2D([], [], color="0.2", lw=1.2, label="equal to full GR"))
            ax.legend(
                handles=handles, loc="upper left", bbox_to_anchor=(0.0, 0.945),
                frameon=False, fontsize=9.5, handlelength=1.8, labelspacing=0.3,
            )
            ax.text(0.05, 0.985, name, transform=ax.transAxes, fontsize=11.5, va="top")
            ax.set_xlim(-0.06, 1.05)
            ax.set_ylim(0.8, 3.2)
            ax.set_xlabel(r"$\Omega/\Omega_{\rm p}$")
            ax.set_xticks([0, 0.5, 1.0])
            ax.xaxis.set_minor_locator(AutoMinorLocator(5))
            ax.yaxis.set_minor_locator(AutoMinorLocator(5))
            ax.tick_params(which="both", direction="in", top=True, right=True)
            ax.tick_params(which="major", length=6)
            ax.tick_params(which="minor", length=3)
        axs[0].set_ylabel("quadrupole estimate / full GR")
        fig.tight_layout(w_pad=0.6)
        fig.savefig(out_dir / "figure3.pdf", metadata={"CreationDate": None})
        plt.close(fig)

    _write_csv(
        out_dir / "figure3_data.csv",
        [
            "eos",
            "M_nonrot_Msun",
            "Omega_over_Omega_p",
            "regime",
            "P_quad_over_P_full",
            "E_quad_over_E_full",
            "gamma_quad_over_gamma_full",
        ],
        csv_rows,
    )


def render_figure4(out_dir: Path) -> None:
    """Figure 4: growth rates of unstable l=m=3 and l=m=2 f-modes versus Omega/Omega_p."""
    a1 = _group_by_sequence(load_table_a1())
    seqs = {(r["eos"], float(r["M_nonrot_label_Msun"])): r for r in load_sequences()}

    col_map = {1.8: "#0b5394", 1.4: "#b45309"}
    sty = {
        (1.8, 3): dict(marker="D", ms=7.4),
        (1.4, 3): dict(marker="^", ms=7.4),
        (1.8, 2): dict(marker="o", ms=6.0),
        (1.4, 2): dict(marker="s", ms=5.8),
    }
    ls_map = {3: "-", 2: (0, (4, 2))}
    rc = {
        "font.size": 12,
        "font.family": "serif",
        "mathtext.fontset": "dejavuserif",
        "axes.linewidth": 1.0,
    }
    csv_rows: list[dict[str, object]] = []
    with plt.rc_context(rc):
        fig, axs = plt.subplots(1, 3, figsize=(8, 6), sharey=True)
        for ax, eos in zip(axs, EOS_ORDER):
            for m_label in MASS_ORDER:
                rows = a1[(eos, m_label)]
                x = np.array([float(r["Omega_over_Omega_p"]) for r in rows], dtype=float)
                for ell in (3, 2):
                    f_col = "f_l3_counter_Hz" if ell == 3 else "f_l2_counter_Hz"
                    g_col = "gamma_l3_counter_per_s" if ell == 3 else "gamma_l2_counter_per_s"
                    f = np.array([float(r[f_col]) for r in rows], dtype=float)
                    g = np.array([float(r[g_col]) for r in rows], dtype=float)
                    grow = g > 0.0
                    if not np.all(np.sign(g) == -np.sign(f)):
                        raise ValueError(f"Sign mismatch for {eos} {m_label} l={ell}")

                    fx = dict(zip(x, f))
                    if ell == 3:
                        fx[float(seqs[(eos, m_label)]["Omega_over_Omega_p_onset_l3"])] = 0.0
                    xs_all = np.array(sorted(fx), dtype=float)
                    fs_all = np.array([fx[a] for a in xs_all], dtype=float)
                    power = 2 * ell + 1
                    ln_k = np.log(g[grow] / np.abs(f[grow]) ** power)

                    t = np.linspace(x[grow].min(), x[grow].max(), 500)
                    y_curve = np.exp(pchip_interpolate(x[grow], ln_k, t)) * np.abs(
                        pchip_interpolate(xs_all, fs_all, t)
                    ) ** power
                    ax.plot(t, y_curve, ls=ls_map[ell], lw=1.5, color=col_map[m_label], zorder=2)
                    ax.plot(
                        x[grow], g[grow], ls="none",
                        mfc=col_map[m_label],
                        mec=col_map[m_label] if ell == 3 else "white",
                        mew=0.9, zorder=4 if ell == 3 else 5,
                        **sty[(m_label, ell)],
                    )
                    for xi, fi, gi in zip(x[grow], f[grow], g[grow]):
                        csv_rows.append(
                            dict(
                                eos=eos,
                                M_nonrot_Msun=f"{m_label:.1f}",
                                ell=ell,
                                Omega_over_Omega_p=float(xi),
                                f_Hz=float(fi),
                                growth_rate_per_s=float(gi),
                            )
                        )

            ax.set_yscale("log")
            ax.set_xlim(0.48, 1.03)
            ax.set_ylim(1.5e-10, 3e0)
            ax.xaxis.set_major_locator(MultipleLocator(0.2))
            ax.xaxis.set_minor_locator(AutoMinorLocator(4))
            ax.yaxis.set_major_locator(LogLocator(base=10, numticks=20))
            ax.yaxis.set_minor_locator(
                LogLocator(base=10, subs=np.arange(2, 10) * 0.1, numticks=80)
            )
            ax.yaxis.set_minor_formatter(NullFormatter())
            ax.tick_params(which="major", direction="in", length=6, top=True, right=True)
            ax.tick_params(which="minor", direction="in", length=3, top=True, right=True)
            for v, lab in (
                (600.0, r"$\tau=10$ min"),
                (86400.0, r"$\tau=1$ day"),
                (SEC_PER_YEAR, r"$\tau=1$ yr"),
            ):
                ax.axhline(1.0 / v, color="0.87", lw=0.8, zorder=0)
                ax.text(0.492, 1.15 / v, lab, color="0.45", fontsize=8.9, ha="left", va="bottom")

            handles, labels = [], []
            for m_label in MASS_ORDER:
                for ell in (3, 2):
                    handles.append(
                        Line2D(
                            [], [], color=col_map[m_label], ls=ls_map[ell], lw=1.5,
                            mfc=col_map[m_label],
                            mec=col_map[m_label] if ell == 3 else "white",
                            mew=0.9, **sty[(m_label, ell)],
                        )
                    )
                    labels.append(rf"${m_label}\,M_\odot$, $\ell=m={ell}$")
            ax.legend(
                handles, labels, loc="upper left", title=eos, title_fontsize=11.5,
                fontsize=8.9, frameon=False, handlelength=2.6, labelspacing=0.2,
                borderaxespad=0.5, handletextpad=0.6, alignment="left",
            )
            ax.set_xlabel(r"$\Omega/\Omega_{\rm p}$", fontsize=13)
        axs[0].set_ylabel(r"growth rate $1/\tau$ (s$^{-1}$)", fontsize=13)
        fig.tight_layout(w_pad=0.5)
        fig.savefig(out_dir / "figure4.pdf", metadata={"CreationDate": None})
        plt.close(fig)

    _write_csv(
        out_dir / "figure4_data.csv",
        ["eos", "M_nonrot_Msun", "ell", "Omega_over_Omega_p", "f_Hz", "growth_rate_per_s"],
        csv_rows,
    )


def render_figure5(out_dir: Path) -> None:
    """Figure 5: inertial-frame frequencies in full GR vs fixed spacetime."""
    a1 = _group_by_sequence(load_table_a1())
    fs = _group_by_sequence(load_fixed_spacetime())

    col_map = {1.8: "#0b5394", 1.4: "#b45309"}
    sty = {
        (1.8, 2): dict(marker="o", ms=5.6),
        (1.4, 2): dict(marker="s", ms=5.2),
        (1.8, 3): dict(marker="D", ms=5.8),
        (1.4, 3): dict(marker="^", ms=6.2),
    }
    dash = (0, (4, 2))

    series: dict[tuple[str, float, int], dict[str, np.ndarray]] = {}
    csv_rows: list[dict[str, object]] = []
    for ell in (2, 3):
        f_col = "f_l2_counter_Hz" if ell == 2 else "f_l3_counter_Hz"
        for eos, m_label in SEQUENCE_ORDER:
            r_gr = a1[(eos, m_label)]
            r_fs = fs[(eos, m_label)]
            x = np.array([float(r["Omega_over_Omega_p"]) for r in r_fs], dtype=float)
            f_gr = np.array([float(r[f_col]) for r in r_gr], dtype=float) / 1.0e3
            f_cow = np.array([float(r[f_col]) for r in r_fs], dtype=float) / 1.0e3
            series[(eos, m_label, ell)] = dict(x=x, f_gr=f_gr, f_cow=f_cow)
            for xi, fg, fc in zip(x, f_gr, f_cow):
                csv_rows.append(
                    dict(
                        eos=eos,
                        M_nonrot_Msun=f"{m_label:.1f}",
                        ell=ell,
                        Omega_over_Omega_p=float(xi),
                        f_fullgr_kHz=float(fg),
                        f_fixed_spacetime_kHz=float(fc),
                    )
                )

    def plot_curves(ax, ell: int, ms_scale: float = 1.0, lw: float = 1.4, mew: float = 1.25) -> None:
        for eos, m_label in SEQUENCE_ORDER:
            s = series[(eos, m_label, ell)]
            col = col_map[m_label]
            mk = sty[(m_label, ell)]["marker"]
            ms = sty[(m_label, ell)]["ms"] * ms_scale
            t = np.linspace(s["x"].min(), s["x"].max(), 500)
            ax.plot(t, cubic_spline_not_a_knot(s["x"], s["f_cow"], t), ls=dash, lw=lw, color=col, zorder=2)
            ax.plot(
                s["x"], s["f_cow"], ls="none", marker=mk, ms=ms,
                mfc="white", mec=col, mew=mew, zorder=3,
            )
            ax.plot(t, cubic_spline_not_a_knot(s["x"], s["f_gr"], t), ls="-", lw=lw, color=col, zorder=4)
            ax.plot(
                s["x"], s["f_gr"], ls="none", marker=mk, ms=ms,
                mfc=col, mec=col, mew=mew, zorder=5,
            )

    rc = {
        "font.size": 12,
        "font.family": "serif",
        "mathtext.fontset": "dejavuserif",
        "axes.linewidth": 1.0,
    }
    with plt.rc_context(rc):
        fig, axs = plt.subplots(1, 2, figsize=(8, 6), sharey=True)
        ylim = (-1.45, 3.45)
        xlim = (-0.04, 1.04)

        for ax, ell, title in (
            (axs[0], 2, r"(a) $\ell=m=2$"),
            (axs[1], 3, r"(b) $\ell=m=3$"),
        ):
            ax.axhspan(ylim[0], 0.0, color="0.93", zorder=0)
            ax.axhline(0.0, color="0.35", lw=0.9, zorder=1)
            plot_curves(ax, ell, ms_scale=1.0, lw=1.4, mew=1.25)

            ax.set_xlim(*xlim)
            ax.set_ylim(*ylim)
            ax.xaxis.set_major_locator(MultipleLocator(0.2))
            ax.xaxis.set_minor_locator(AutoMinorLocator(4))
            ax.yaxis.set_major_locator(MultipleLocator(0.5))
            ax.yaxis.set_minor_locator(AutoMinorLocator(5))
            ax.tick_params(which="major", direction="in", length=6, top=True, right=True)
            ax.tick_params(which="minor", direction="in", length=3, top=True, right=True)
            ax.set_xlabel(r"$\Omega/\Omega_{\rm p}$", fontsize=13)

            handles, labels = [], []
            for m_label in MASS_ORDER:
                col = col_map[m_label]
                mk = sty[(m_label, ell)]["marker"]
                ms = sty[(m_label, ell)]["ms"]
                handles.append(
                    Line2D([], [], color=col, ls="-", lw=1.4, marker=mk, ms=ms,
                           mfc=col, mec=col, mew=1.25)
                )
                labels.append(rf"${m_label}\,M_\odot$, full GR")
                handles.append(
                    Line2D([], [], color=col, ls=dash, lw=1.4, marker=mk, ms=ms,
                           mfc="white", mec=col, mew=1.25)
                )
                labels.append(rf"${m_label}\,M_\odot$, fixed spacetime")
            ax.legend(
                handles, labels, loc="upper right", bbox_to_anchor=(0.975, 0.985),
                title=title, title_fontsize=11.5, fontsize=9.0,
                frameon=False, handlelength=2.5, labelspacing=0.25,
                borderaxespad=0.35, handletextpad=0.6, alignment="left",
            )

        axs[0].set_ylabel(r"frequency $f$ (kHz)", fontsize=13)
        axs[0].text(0.99, -1.30, "unstable", color="0.38", fontsize=11.0, ha="right", va="bottom", zorder=2)
        axs[1].text(0.02, -1.30, "unstable", color="0.38", fontsize=11.0, ha="left", va="bottom", zorder=2)

        ax0 = axs[0]
        zx0, zx1 = 0.67, 1.015
        zy0, zy1 = -0.12, 0.245
        ax0.add_patch(
            Rectangle((zx0, zy0), zx1 - zx0, zy1 - zy0, fill=False, ec="0.42", lw=0.8, ls="-", zorder=6)
        )
        axins = ax0.inset_axes([0.155, 0.072, 0.485, 0.190])
        axins.set_facecolor("white")
        axins.axhspan(zy0, 0.0, color="0.93", zorder=0)
        axins.axhline(0.0, color="0.35", lw=0.8, zorder=1)
        plot_curves(axins, 2, ms_scale=0.78, lw=1.25, mew=1.05)
        axins.set_xlim(zx0, zx1)
        axins.set_ylim(zy0, zy1)
        axins.xaxis.set_major_locator(MultipleLocator(0.1))
        axins.xaxis.set_minor_locator(AutoMinorLocator(2))
        axins.yaxis.set_major_locator(MultipleLocator(0.1))
        axins.yaxis.set_minor_locator(AutoMinorLocator(2))
        axins.tick_params(which="major", direction="in", length=3.5, labelsize=9.0, top=True, right=True)
        axins.tick_params(which="minor", direction="in", length=2.0, top=True, right=True)
        for sp in axins.spines.values():
            sp.set_edgecolor("0.35")
            sp.set_linewidth(0.8)

        con = ConnectionPatch(
            xyA=(1.0, 1.0), coordsA=axins.transAxes,
            xyB=(zx0, zy0), coordsB=ax0.transData,
            color="0.42", lw=0.8, zorder=6,
        )
        ax0.add_artist(con)
        fig.tight_layout(w_pad=0.6)
        fig.savefig(out_dir / "figure5.pdf", metadata={"CreationDate": None})
        plt.close(fig)

    _write_csv(
        out_dir / "figure5_data.csv",
        [
            "eos",
            "M_nonrot_Msun",
            "ell",
            "Omega_over_Omega_p",
            "f_fullgr_kHz",
            "f_fixed_spacetime_kHz",
        ],
        csv_rows,
    )


def render_figure_a1(out_dir: Path) -> None:
    """Figure A1: 3D simulation waveform and co-rotating l=m=2 frequency convergence."""
    wave = load_3d_waveform()
    ftab = load_3d_frequency_table()

    t = np.array([float(r["t_Msun"]) for r in wave], dtype=float)
    y = np.array([float(r["psi4_22_r60_re"]) for r in wave], dtype=float)

    grid_rows = [r for r in ftab if float(r["grid_spacing_Msun"]) > 0.0]
    if len(grid_rows) != 3:
        raise ValueError(f"Expected 3 finite grid-spacing rows, got {len(grid_rows)}")
    dx_km = np.array([float(r["grid_spacing_km"]) for r in grid_rows], dtype=float)
    fr = np.array([float(r["f_simulation_Hz"]) for r in grid_rows], dtype=float)
    sp = np.array([float(r["spread_four_signals_Hz"]) for r in grid_rows], dtype=float)
    flin = float(grid_rows[0]["f_linear_Hz"])

    extrap_rows = [r for r in ftab if float(r["grid_spacing_Msun"]) == 0.0]
    f0 = float(extrap_rows[0]["f_simulation_Hz"])
    ord_vals = [float(r["f_simulation_Hz"]) for r in extrap_rows[1:]]
    lo, hi = min(ord_vals), max(ord_vals)

    blue, orange = "#0b4f94", "#b5500f"
    rc = {"font.family": "serif", "mathtext.fontset": "dejavuserif", "font.size": 12.5}
    with plt.rc_context(rc):
        fig, (p, q) = plt.subplots(1, 2, figsize=(8, 6), gridspec_kw=dict(width_ratios=[1.15, 1]))
        tr = t - 60.0
        mask = tr > 0.0
        scale = 10.0 ** np.floor(np.log10(np.abs(y[mask]).max()))
        p.plot(tr[mask] * MS_PER_MSUN, y[mask] / scale, color=blue, lw=1.2, label="3D simulation")
        p.set_xlabel(r"$t-r$ (ms)")
        p.set_ylabel(r"Re $\Psi_4^{22}$ ($10^{%d}\,M_\odot^{-2}$)" % int(np.log10(scale)))
        p.axvline(150.0 * MS_PER_MSUN, color="0.2", ls=(0, (1, 1.6)), lw=1.3, label="start of the fit")
        ymax = np.abs(y[mask] / scale).max()
        p.set_ylim(-1.15 * ymax, 1.6 * ymax)
        p.legend(loc="upper right", frameon=False, fontsize=11.5, handlelength=1.6)

        q.axhline(flin, color="0.2", lw=1.4, label="linear calculation", zorder=1)
        q.errorbar(
            dx_km, fr, yerr=sp / 2.0, fmt="o", color=blue, ms=7,
            capsize=3, lw=1.3, label="3D simulation", zorder=3,
        )
        q.errorbar(
            [0.0], [f0], yerr=[[f0 - lo], [hi - f0]], fmt="s", color=orange,
            mfc="white", ms=7, mew=1.5, capsize=3, lw=1.3, label="3D extrapolation", zorder=3,
        )
        q.set_xlim(-0.02, 0.26)
        q.set_ylim(2965, 3045)
        q.set_xlabel("grid spacing (km)")
        q.set_ylabel(r"$|f|$ (Hz)")
        q.legend(loc="upper left", frameon=False, fontsize=11.5, handlelength=1.6)

        for ax in (p, q):
            ax.xaxis.set_minor_locator(AutoMinorLocator(5))
            ax.yaxis.set_minor_locator(AutoMinorLocator(5))
            ax.tick_params(which="both", direction="in", top=True, right=True)
            ax.tick_params(which="major", length=6)
            ax.tick_params(which="minor", length=3)
        fig.tight_layout(w_pad=1.2)
        fig.savefig(out_dir / "figureA1.pdf", metadata={"CreationDate": None})
        plt.close(fig)

    csv_rows: list[dict[str, object]] = []
    for dxi, fri, spi in zip(dx_km, fr, sp):
        csv_rows.append(
            dict(
                panel="right",
                series="3d_simulation",
                x=float(dxi),
                y=float(fri),
                y_err_lo=float(spi / 2.0),
                y_err_hi=float(spi / 2.0),
            )
        )
    csv_rows.append(
        dict(
            panel="right",
            series="3d_extrapolation",
            x=0.0,
            y=float(f0),
            y_err_lo=float(f0 - lo),
            y_err_hi=float(hi - f0),
        )
    )
    csv_rows.append(
        dict(panel="right", series="linear_calculation", x=0.0, y=float(flin), y_err_lo=0.0, y_err_hi=0.0)
    )
    for ti, yi in zip(tr[mask] * MS_PER_MSUN, y[mask] / scale):
        csv_rows.append(
            dict(panel="left", series="psi4_22_r60_re_scaled", x=float(ti), y=float(yi), y_err_lo="", y_err_hi="")
        )
    _write_csv(
        out_dir / "figureA1_data.csv",
        ["panel", "series", "x", "y", "y_err_lo", "y_err_hi"],
        csv_rows,
    )


def render_all(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    for fn in (
        render_figure1,
        render_figure2,
        render_figure3,
        render_figure4,
        render_figure5,
        render_figure_a1,
    ):
        fn(out_dir)
