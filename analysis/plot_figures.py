#!/usr/bin/env python3
"""Draws Fig. 6, Fig. 8 and Fig. 9 of the paper from the testbed result files.

Needs these three files in one folder (the folder you pass on the command line):
    results_dyn46.csv    (first session: none, static, PID K5, PID K50, lqr_orig, vfrot)
    results_dyn46h.csv   (second session: vfrot, lqr_orig, hyb)
    ts_dyn46h.csv        (time series of the second session)

Usage:   python3 plot_figures.py <folder>
Output (same folder, each figure as its own PDF and PNG):
    fig5_flipflop.pdf (needs flipflop_fig.png in the folder), fig6_comparison.pdf, fig7_capability_matrix.pdf,
    fig8_s3_behavior.pdf, fig9_fairness_cost_latency.pdf
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

folder = sys.argv[1] if len(sys.argv) > 1 else "."
b = pd.read_csv(os.path.join(folder, "results_dyn46.csv"))
a = pd.read_csv(os.path.join(folder, "results_dyn46h.csv"))
ts = pd.read_csv(os.path.join(folder, "ts_dyn46h.csv"))

plt.rcParams.update({
    "font.size": 8, "axes.labelsize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7,
    "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
    "savefig.dpi": 300, "pdf.fonttype": 42,
})

# (mode, param, label, dataframe, colour); hyb comes from the second session
CTRL = [("none", "na", "No control", b, "#8c8c8c"),
        ("static", "S4500", "Static 4500", b, "#c9b458"),
        ("pid", "T40_K5", "PID [9] K5", b, "#5aa0d6"),
        ("pid", "T40_K50", "PID [9] K50", b, "#2f6fa8"),
        ("lqr_orig", "T40_paperK", "LQR [10]", b, "#d98b3a"),
        ("vfrot", "0.8_1_2_0.94", "vfrot", b, "#4c9a6a"),
        ("hyb", "T60_paperK", "hyb*", a, "#b2406b")]


def vals(df, sc, mode, param, col):
    d = df[(df.scenario == sc) & (df["mode"] == mode) & (df.param == param)].sort_values("rep")
    return d[col].values


def grouped_bars(ax, scenarios, col, ylabel, ylim=None):
    n = len(CTRL)
    w = 0.8 / n
    for j, (m, p, lab, df, colour) in enumerate(CTRL):
        for i, sc in enumerate(scenarios):
            v = vals(df, sc, m, p, col)
            x = i - 0.4 + w * (j + 0.5)
            ax.bar(x, np.nanmean(v), w * 0.92, color=colour, hatch="///" if m == "hyb" else None,
                   edgecolor="#5a1f38" if m == "hyb" else "white", linewidth=0.4,
                   label=lab if i == 0 else None)
            ax.scatter(np.full(len(v), x) + np.linspace(-w * 0.25, w * 0.25, len(v)), v,
                       s=3, color="k", alpha=0.55, zorder=3, linewidths=0)
    ax.set_xticks(range(len(scenarios)))
    ax.set_xticklabels(scenarios)
    ax.set_ylabel(ylabel)
    if ylim:
        ax.set_ylim(*ylim)


def panel_letter(ax, letter):
    ax.text(-0.18, 1.02, letter, transform=ax.transAxes, fontsize=9, fontweight="bold", va="bottom")


def bottom_legend(fig, ax, ncol, note):
    h, l = ax.get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=ncol, fontsize=6.5, handlelength=1.2,
               columnspacing=0.9, bbox_to_anchor=(0.5, -0.02))
    fig.text(0.5, -0.075, note, ha="center", fontsize=6.5)


def save(fig, name):
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(folder, f"{name}.{ext}"), bbox_inches="tight")
    plt.close(fig)


NOTE = "* hyb measured in a second session; n = 6 repeats per bar, dots are repeats."

# ---------------------------------------------------------------- Fig. 6
fig, axs = plt.subplots(1, 3, figsize=(7.2, 3.2), gridspec_kw={"width_ratios": [3, 3, 2]})
grouped_bars(axs[0], ["S1", "S2", "S3"], "slo_ok_worst", "Victim SLO score", (0, 1.05))
grouped_bars(axs[1], ["S1", "S2", "S3"], "flooder_total_gbps", "Flooder total (Gbit/s)")
grouped_bars(axs[2], ["S2", "S3"], "jain_fairness", "Jain index", (0.25, 1.05))
axs[0].axhline(0.95, color="k", lw=0.5, ls=":")
for ax, l in zip(axs, "abc"):
    panel_letter(ax, l)
bottom_legend(fig, axs[0], 7, NOTE)
fig.tight_layout(rect=(0, 0.06, 1, 1))
save(fig, "fig6_comparison")

# ---------------------------------------------------------------- Fig. 9
fig, axs = plt.subplots(1, 3, figsize=(7.2, 3.0), gridspec_kw={"width_ratios": [2.2, 1.6, 1.6]})
grouped_bars(axs[0], ["S2", "S3"], "jain_fairness", "Jain index", (0.25, 1.05))
grouped_bars(axs[1], ["S3"], "cpu_mean", "Host CPU in S3 (%)", (0, 105))
grouped_bars(axs[2], ["S3"], "v2_rtt_p99_ms", "RTT p99 in S3 (ms)")
axs[2].axhline(2.0, color="k", lw=0.5, ls=":")
for ax, l in zip(axs, "abc"):
    panel_letter(ax, l)
bottom_legend(fig, axs[0], 7, NOTE)
fig.tight_layout(rect=(0, 0.06, 1, 1))
save(fig, "fig9_fairness_cost_latency")

# ---------------------------------------------------------------- Fig. 8
REF_V1, REF_V2 = 9.012, 10.013          # reference throughput of the victims in S3 (Gbit/s)
S3 = ts[(ts.scenario == "S3") & (ts["mode"] != "alone")].copy()
S3["ratio"] = np.minimum(S3.v1_gbps_1s / REF_V1, S3.v2_gbps_1s / REF_V2).clip(upper=1.1)
S3["u_victims"] = S3[["uV1", "uV2"]].mean(axis=1)
S3["tb"] = (S3.t / 0.5).round() * 0.5   # 0.5 s bins
COL = {"vfrot": "#4c9a6a", "lqr_orig": "#d98b3a", "hyb": "#b2406b"}
LAB = {"vfrot": "vfrot", "lqr_orig": "LQR [10]", "hyb": "hyb"}


def curve(mode, col):
    d = S3[(S3["mode"] == mode) & (S3.tb >= 1) & (S3.tb <= 40)]
    g = d.groupby(["rep", "tb"])[col].mean().unstack("rep")
    return g.index.values, g.mean(axis=1).values, g.std(axis=1).values


fig = plt.figure(figsize=(7.2, 5.8))
gs = fig.add_gridspec(3, 1, height_ratios=[1.2, 1, 0.8], hspace=0.55)
ax1 = fig.add_subplot(gs[0])
ax2 = fig.add_subplot(gs[1], sharex=ax1)
ax3 = fig.add_subplot(gs[2])
for m in ["vfrot", "lqr_orig", "hyb"]:
    x, y, s = curve(m, "ratio")
    ax1.plot(x, y, color=COL[m], lw=1.2, label=LAB[m])
    ax1.fill_between(x, np.clip(y - s, 0, None), y + s, color=COL[m], alpha=0.15, lw=0)
ax1.axhline(0.95, color="k", lw=0.5, ls=":")
ax1.set_ylabel("Victim score")
ax1.set_ylim(0, 1.15)
for m in ["lqr_orig", "hyb"]:
    x, y, s = curve(m, "u_victims")
    ax2.plot(x, y, color=COL[m], lw=1.2)
    ax2.fill_between(x, np.clip(y - s, 0, 1), np.clip(y + s, 0, 1), color=COL[m], alpha=0.15, lw=0)
ax2.set_ylabel("Drop fraction\non victims")
ax2.set_xlabel("Time (s)")
ax2.set_ylim(0, 1.02)
for ax in (ax1, ax2):
    for t0 in (6, 12, 18):
        ax.axvline(t0, color="#999", lw=0.5, ls="--")
    for t0 in (28, 34):
        ax.axvline(t0, color="#999", lw=0.5, ls=":")
    ax.set_xlim(0, 40)
for t0, l in [(0.5, "A on"), (6, "B on"), (12, "C on"), (18, "D on"), (28, "A off"), (34, "B off")]:
    ax1.text(t0 + 0.2, 1.17, l, fontsize=6.5, color="#555", va="bottom", clip_on=False)
REP = 2    # repeat shown in panel c
d = S3[(S3["mode"] == "lqr_orig") & (S3.rep == REP) & (S3.ctl == 1) & (S3.t >= 18) & (S3.t < 28)]
ax3.step(d.t, d.uV1, where="post", color=COL["lqr_orig"], lw=1.0)
ax3.scatter(d.t, d.uV1, s=6, color=COL["lqr_orig"], zorder=3)
ax3.set_xlabel(f"Time (s), repeat {REP}, LQR [10]")
ax3.set_ylabel("Drop fraction\nof V1")
ax3.set_ylim(-0.05, 1.0)
ax3.set_xlim(18, 28)
for ax, l in zip((ax1, ax2, ax3), "abc"):
    panel_letter(ax, l)
h, l = ax1.get_legend_handles_labels()
fig.legend(h, l, loc="lower center", ncol=3, fontsize=7, bbox_to_anchor=(0.5, -0.025))
save(fig, "fig8_s3_behavior")

# ---------------------------------------------------------------- Fig. 7 (capability matrix, entries from Table VI)
COLS = ["Emulated or\nreal data plane", "Acts on tenant\ntraffic in data plane", "Controls CPU of\nsoftware data plane",
        "Control step\nbelow 1 s", "Victim-rate SLO\nas feedback"]
ROWS = [("[1] Peng 2025", [0, 0, 0, 0, 0]), ("[2] Mehraban 2025", [0, 0, 0, 0, 0]),
        ("[3] Lu 2025", [0, 0, 0, 0, 0]), ("[4] Chen 2025", [0, 0, 0, 0, 0]),
        ("[5] \u0130pek 2025", [1, 0, 0, 0, 0]), ("[6] Shirani 2025", [0, 0, 0, 0, 0]),
        ("[7] Alyanbaawi 2025", [1, 0, 0, 0, 0]), ("[8] Rahhal 2026", [1, 0, 0, 0, 0]),
        ("[9] Bi\u0161evac (PID)", [1, 1, 1, 1, 0]), ("[10] Bi\u0161evac (LQR)", [1, 1, 1, 1, 0]),
        ("This work", [1, 1, 1, 1, 1])]
fig, ax = plt.subplots(figsize=(7.2, 4.4))
for i, (name, row) in enumerate(ROWS):
    y = len(ROWS) - 1 - i
    ours = name == "This work"
    ax.text(-0.6, y, name, ha="right", va="center", fontsize=7.5, fontweight="bold" if ours else None)
    for j, v in enumerate(row):
        if v:
            ax.scatter(j, y, marker="s", s=60, color="#009e73" if ours else "#0072b2", zorder=3)
        else:
            ax.scatter(j, y, marker="o", s=40, facecolor="none", edgecolor="#999999", linewidths=1.2, zorder=3)
for j, c in enumerate(COLS):
    ax.text(j, len(ROWS) - 0.35, c, ha="center", va="bottom", fontsize=7)
ax.axhline(0.5, color="#bbbbbb", lw=0.8)
ax.scatter([], [], marker="s", s=40, color="#0072b2", label="yes")
ax.scatter([], [], marker="o", s=30, facecolor="none", edgecolor="#999999", linewidths=1.2, label="no")
ax.legend(loc="upper center", bbox_to_anchor=(0.45, -0.02), ncol=2, fontsize=7.5)
ax.set_xlim(-0.6, len(COLS) - 0.4)
ax.set_ylim(-0.6, len(ROWS) - 0.3)
ax.axis("off")
save(fig, "fig7_capability_matrix")

# ---------------------------------------------------------------- Fig. 5 (your own figure, written by your VM code): PNG -> PDF
src = os.path.join(folder, "flipflop_fig.png")
if os.path.exists(src):
    img = plt.imread(src)
    h, w = img.shape[:2]
    fig = plt.figure(figsize=(7.2, 7.2 * h / w))
    fig.add_axes([0, 0, 1, 1]).imshow(img)
    plt.gca().axis("off")
    fig.savefig(os.path.join(folder, "fig5_flipflop.pdf"), dpi=300)
    plt.close(fig)
else:
    print("flipflop_fig.png not found in the folder: Fig. 5 PDF skipped")

print("done: PDF and PNG files for Fig. 6, 7, 8, 9 (and Fig. 5 PDF) in", os.path.abspath(folder))
