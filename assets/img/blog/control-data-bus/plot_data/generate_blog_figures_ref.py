#!/usr/bin/env python3
"""Generate 3 publication-grade real-data figures for the Control/Data Bus blog post."""
import re
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUT_DIR = Path("/apdcephfs_tj5/share_300719894/user/guhao/guhao_home_page/assets/img/blog/control-data-bus")
OUT_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR = Path("/apdcephfs_tj5/share_300719894/user/guhao/LoopLM/LoRM/works/sps_ladder/logs")

# Match color.png + inkling_color.png palette (Cobalt Blue x Electric Violet x Slate x Jet Charcoal)
INK = "#1C1D20"
INK2 = "#444746"
INK3 = "#74899D"
LINE = "#E5E7EB"
SOFT = "#F5F7FA"
BLUE = "#2454C6"       # Data Bus (Cobalt Blue)
BLUE_L = "#6B93E8"
VIOLET = "#5B43D6"     # Control Bus (Electric Violet)
RED = "#5B43D6"        # Keep alias synced to Control Violet
GREEN = "#1F6E5C"
AMBER = "#9A6700"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10.5,
    "axes.edgecolor": LINE,
    "axes.linewidth": 0.9,
    "axes.labelcolor": INK,
    "xtick.color": INK2,
    "ytick.color": INK2,
    "text.color": INK,
    "grid.color": "#EBEBEB",
    "grid.linewidth": 0.7,
    "figure.facecolor": "#FFFFFF",
    "axes.facecolor": "#FFFFFF",
    "legend.frameon": True,
    "legend.facecolor": "#FFFFFF",
    "legend.edgecolor": LINE,
    "legend.framealpha": 0.95,
})


def style_ax(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(True, linestyle="--", alpha=0.7)
    ax.set_axisbelow(True)


# =====================================================================
# Figure 1 (Pure 1-Pass, Zero-ALF): Attention Linear CKA + SwiGLU FFN h_0 Weight
# =====================================================================
def make_fig1():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.4), dpi=300)

    # Panel A: 1-Pass Attention Linear CKA(proj, h_0) across depth bands L0-3, L4-7, L8-11
    x = np.array([0, 1, 2])
    labels = ["Shallow\n(L0–L3)", "Middle\n(L4–L7)", "Deep\n(L8–L11)"]

    q_attnres = [0.70, 0.45, 0.31]
    k_attnres = [0.70, 0.49, 0.51]
    v_attnres = [0.84, 0.55, 0.79]
    v_std = [0.77, 0.60, 0.58]

    ax1.plot(x, v_attnres, "-o", color=BLUE, lw=2.6, ms=7.2, label="V — 1-Pass AttnRes (Data Bus)")
    ax1.plot(x, v_std, ":^", color=INK3, lw=1.9, ms=6.2, label="V — Std Single-Stream (suppressed)")
    ax1.plot(x, k_attnres, "-.d", color="#7B6FE0", lw=1.8, ms=5.5, label="K — 1-Pass AttnRes (bridge)")
    ax1.plot(x, q_attnres, "-s", color=VIOLET, lw=2.5, ms=6.8, label="Q — 1-Pass AttnRes (Control Bus)")

    ax1.annotate("Deep U-rebound\n(0.79 vs 0.58)", xy=(2, 0.79), xytext=(1.18, 0.855),
                 arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.3),
                 fontsize=9, fontweight="bold", color=BLUE)
    ax1.annotate("Q plunges to 0.31", xy=(2, 0.31), xytext=(1.22, 0.245),
                 arrowprops=dict(arrowstyle="->", color=VIOLET, lw=1.3),
                 fontsize=9, fontweight="bold", color=VIOLET)

    ax1.set_xticks(x)
    ax1.set_xticklabels(labels)
    ax1.set_ylim(0.20, 0.94)
    ax1.set_ylabel("Linear CKA with Token Embedding $h_0$")
    ax1.set_title("A. Attention: $Q, K$ vs. $V$ Depth $h_0$ Anchoring (1-Pass)", fontweight="bold", pad=10)
    style_ax(ax1)
    ax1.legend(loc="lower left", fontsize=8.2)

    # Panel B: Pure 1-Pass SwiGLU FFN — symmetric zero-init AttnRes weights onto h_0 across L0..L11
    layers = np.arange(12)
    gate_h0 = np.array([0.023, 0.014, 0.099, 0.036, 0.055, 0.205, 0.297, 0.426, 0.540, 0.418, 0.355, 0.302]) * 100
    up_h0 = np.array([0.857, 0.646, 0.142, 0.670, 0.754, 0.437, 0.789, 0.540, 0.463, 0.559, 0.495, 0.218]) * 100
    up_only_h0 = np.array([0.942, 0.715, 0.578, 0.844, 0.688, 0.765, 0.809, 0.713, 0.704, 0.688, 0.657, 0.203]) * 100

    ax2.plot(layers, up_only_h0, "--o", color=BLUE_L, lw=1.8, ms=5.0, label=r"$W_{\mathrm{up}}$ ($W_{\mathrm{gate}}$ on $h_{\mathrm{cur}}$, 58–94%)")
    ax2.plot(layers, up_h0, "-o", color=BLUE, lw=2.5, ms=6.2, label=r"$W_{\mathrm{up}}$ (Free symmetric 1-Pass)")
    ax2.plot(layers, gate_h0, "-s", color=VIOLET, lw=2.5, ms=6.0, label=r"$W_{\mathrm{gate}}$ (Free symmetric 1-Pass)")
    ax2.fill_between(layers[:7], gate_h0[:7], up_h0[:7], where=(up_h0[:7] > gate_h0[:7]), color=BLUE, alpha=0.07)

    ax2.annotate(r"$W_{\mathrm{up}}$ anchors to $h_0$" + "\n(65%–86%)", xy=(0, 85.7), xytext=(1.6, 90),
                 arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.2),
                 fontsize=8.5, fontweight="bold", color=BLUE)
    ax2.annotate(r"$W_{\mathrm{gate}}$ stays on deep $h_{\mathrm{cur}}$" + "\n(1%–6% on $h_0$)", xy=(3, 3.6), xytext=(5.5, 4.5),
                 arrowprops=dict(arrowstyle="->", color=VIOLET, lw=1.2),
                 fontsize=8.3, fontweight="bold", color=VIOLET)

    ax2.set_xticks(layers)
    ax2.set_xticklabels([f"L{i}" for i in layers], fontsize=8.8)
    ax2.set_ylim(-3, 104)
    ax2.set_xlabel("Transformer Layer (134M, 12 Layers)")
    ax2.set_ylabel("Learned AttnRes Weight on $h_0$ (%)")
    ax2.set_title(r"B. SwiGLU FFN: $W_{\mathrm{gate}}$ vs. $W_{\mathrm{up}}$ Readout (1-Pass)", fontweight="bold", pad=10)
    style_ax(ax2)
    ax2.legend(loc="upper right", fontsize=7.9)

    fig.tight_layout(w_pad=2.4)
    fig.savefig(OUT_DIR / "fig1_cka_probe.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


# =====================================================================
# Figure 2: TPP=50 4-Scale Scaling Law + Real 271M & 778M Val Loss Curves
# =====================================================================
def parse_eval_traj(log_file: Path, run_name: str):
    cur = None
    pts = []
    for line in log_file.read_text(errors="ignore").splitlines():
        m_start = re.search(r"run=(p14-\S+)", line)
        if "QUEUE START" in line and m_start:
            cur = m_start.group(1)
        if cur == run_name and "eval/nll=" in line:
            ms = re.search(r"step (\d+).*eval/nll=([0-9.]+)", line)
            if ms:
                pts.append((int(ms.group(1)), float(ms.group(2))))
    return pts


def make_fig2():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.4, 4.6), dpi=300)

    # Panel A: TPP=50 Scaling Law (60M -> 134M -> 271M completed; 778M official Trans + mid-flight delta)
    params_done = np.array([60.0, 134.1, 271.1])
    nll_trans = np.array([2.8115, 2.5285, 2.3283])
    nll_attn = np.array([2.7877, 2.4923, 2.2958])
    nll_2tr = np.array([2.7587, 2.4763, 2.2826])

    ax1.plot(params_done, nll_trans, "-o", color=INK3, lw=2.0, ms=7, label="Std Transformer (1-Pass)")
    ax1.plot(params_done, nll_attn, "-s", color=INK, lw=2.2, ms=7, label="Std Block AttnRes (1-Pass)")
    ax1.plot(params_done, nll_2tr, "-D", color=BLUE, lw=2.6, ms=7.5, label="2-Track × 5-Role (+0.03% params)")

    # Official LoRM 778M u50 Transformer reference point (2.0878)
    ax1.scatter([777.9], [2.0878], marker="o", s=65, facecolors="none", edgecolors=INK3, lw=1.8, zorder=5)
    ax1.plot([271.1, 777.9], [2.3283, 2.0878], ":", color=INK3, lw=1.4)
    ax1.annotate("778M Trans\n(LoRM ref: 2.0878)", xy=(777.9, 2.0878), xytext=(295, 2.095),
                 arrowprops=dict(arrowstyle="->", color=INK3, lw=1.1), fontsize=8.3, color=INK2)

    # Annotate exact ΔNLL at each completed scale
    for p, yt, ya, y2 in zip(params_done, nll_trans, nll_attn, nll_2tr):
        ax1.annotate(f"−{yt - y2:.3f}", xy=(p, y2), xytext=(0, -16), textcoords="offset points",
                     ha="center", fontsize=8.5, fontweight="bold", color=BLUE)

    ax1.set_xscale("log")
    ax1.set_xticks([60, 134, 271, 778])
    ax1.get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
    ax1.set_xticklabels(["60M\n(1.36B tok)", "134M\n(4.25B tok)", "271M\n(10.3B tok)", "778M\n(34.0B tok)"])
    ax1.set_xlim(48, 960)
    ax1.set_ylim(2.04, 2.88)
    ax1.set_xlabel("Model Scale (Iso-TPP = 50 × $N_{\\mathrm{non\\text{-}emb}}$)")
    ax1.set_ylabel("Validation NLL (↓)")
    ax1.set_title("A. 1-Pass Iso-TPP=50 Scaling Curve (0% Extra FLOPs)", fontweight="bold", pad=10)
    style_ax(ax1)
    ax1.legend(loc="upper right", fontsize=8.5)

    # Panel B: Real 778M u50 Validation Loss vs Steps (directly parsed from live logs!)
    pts_attn_778 = parse_eval_traj(LOG_DIR / "p14_778m_attnres_r0_node0.latest.log", "p14-778m-1pass-attnres-u50-s0")
    pts_2tr_778 = parse_eval_traj(LOG_DIR / "p14_778m_2tr5r_r0_node0.latest.log", "p14-778m-1pass-2track-5role-u50-s0")

    s_a, v_a = zip(*pts_attn_778)
    s_2, v_2 = zip(*pts_2tr_778)

    ax2.plot(np.array(s_a) / 1000, v_a, "-s", color=INK, lw=2.2, ms=5.5, label="778M Std AttnRes (4.825 GFLOPs/tok)")
    ax2.plot(np.array(s_2) / 1000, v_2, "-D", color=BLUE, lw=2.6, ms=6.0, label="778M 2-Track × 5-Role (4.825 GFLOPs/tok)")

    # Iso-loss speedup callout: step 36k (2.1655) beats step 44k (2.1669)
    ax2.hlines(2.1669, 36.0, 44.0, colors=RED, linestyles="--", lw=1.6)
    ax2.annotate("", xy=(36.0, 2.1669), xytext=(44.0, 2.1669),
                 arrowprops=dict(arrowstyle="<->", color=RED, lw=1.6))
    ax2.text(40.0, 2.154, "36k beats 44k\n(>1.22× iso-loss speedup\non top of AttnRes!)",
             ha="center", va="top", fontsize=8.5, fontweight="bold", color=RED,
             bbox=dict(boxstyle="round,pad=0.3", fc="#FFF5F5", ec="#F5C2C7", lw=0.8))

    # Inset showing 271M full 19.6k trajectory (including WSD linear decay!)
    ins = ax2.inset_axes([0.46, 0.50, 0.50, 0.44])
    pts_t271 = parse_eval_traj(LOG_DIR / "p14_134_271_q_r0_node0.latest.log", "p14-271m-1pass-transformer-u50-s0")
    pts_a271 = parse_eval_traj(LOG_DIR / "p14_134_271_q_r0_node0.latest.log", "p14-271m-1pass-attnres-u50-s0")
    pts_2271 = parse_eval_traj(LOG_DIR / "p14_134_271_q_r0_node0.latest.log", "p14-271m-1pass-2track-5role-u50-s0")
    for pts, col, lbl in [(pts_t271, INK3, "Trans"), (pts_a271, INK, "AttnRes"), (pts_2271, BLUE, "2Tr×5R")]:
        xs, ys = zip(*pts)
        ins.plot(np.array(xs) / 1000, ys, lw=1.6, color=col, label=lbl)
    ins.set_title("271M u50 Full Trajectory (WSD)", fontsize=8, fontweight="bold", pad=3)
    ins.set_xlabel("Steps (k)", fontsize=7.5, labelpad=1)
    ins.set_ylabel("Val NLL", fontsize=7.5, labelpad=1)
    ins.tick_params(labelsize=7)
    ins.grid(True, linestyle=":", alpha=0.6)
    ins.spines["top"].set_visible(False)
    ins.spines["right"].set_visible(False)
    ins.legend(fontsize=6.8, loc="upper right", frameon=True)

    ax2.set_xlabel("Training Steps (thousands, global batch = 256)")
    ax2.set_ylabel("Validation NLL (↓)")
    ax2.set_title("B. 778M u50 Live Val Loss & 271M Full Curve", fontweight="bold", pad=10)
    ax2.set_xlim(2, 46.5)
    ax2.set_ylim(2.105, 2.47)
    style_ax(ax2)
    ax2.legend(loc="lower left", fontsize=8.3)

    fig.tight_layout(w_pad=2.4)
    fig.savefig(OUT_DIR / "fig2_scaling_loss.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


# =====================================================================
# Figure 3: 1-Pass 2x2 Synergy + 1x Decode LF & O(1) Pareto Frontier
# =====================================================================
def make_fig3():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.4, 4.7), dpi=300)

    # Panel A: 1-Pass 2x2 Factorial Synergy (134M u100, Overall Macro BPB ↓)
    names_a = [
        "Subspace Slice\n[512S | 256P]",
        "1-Track + 5-Role\n(Read-Only)",
        "RD-AttnRes\n(QK|V Only)",
        "2-Track HC+AttnRes\n(Write-Only)",
        "Std Block AttnRes\n(Baseline)",
        "2-Track × 5-Role\n(Free Learn)",
        "2-Track × 5-Role\n(LM-Head Isolated)",
    ]
    vals_a = [1.1752, 1.1336, 1.1331, 1.1323, 1.1306, 1.1226, 1.1220]
    cols_a = [RED, "#9AA0A6", "#9AA0A6", "#9AA0A6", INK, BLUE, GREEN]

    ya = np.arange(len(names_a))
    ax1.barh(ya, vals_a, height=0.62, color=cols_a)
    ax1.axvline(1.1306, color=INK, linestyle="--", lw=1.1, alpha=0.7)
    for i, v in enumerate(vals_a):
        delta = v - 1.1306
        tag = f" ({delta:+.4f})" if i != 4 else " (base)"
        ax1.text(v + 0.0012, i, f"{v:.4f}{tag}", va="center", fontsize=8.3,
                 fontweight="bold" if i >= 5 else "normal", color=cols_a[i] if i != 4 else INK)

    ax1.set_yticks(ya)
    ax1.set_yticklabels(names_a, fontsize=8.8)
    ax1.invert_yaxis()
    ax1.set_xlim(1.105, 1.198)
    ax1.set_xlabel("109-Task OLMES Macro BPB (↓, Lower is Better)")
    ax1.set_title("A. 1-Pass 2×2 Factorial Synergy (134M, No-LF)", fontweight="bold", pad=10)
    style_ax(ax1)

    # Panel B: 1x Decode LF & O(1) Frontier (134M u100, Overall Macro BPB ↓)
    names_b = [
        "Std ALF + full_grad\n[O(L), 1× decode]",
        "O(1) Sym. 2S+2P\n[8-stream]",
        "R=4 MidLoop SOTA\n[O(L), 4× decode!]",
        "O(1) Asym. 1C+3S\n[4-stream, -15G VRAM]",
        "O(L) Role-ALF (Ctrl)\n[Read-isolated]",
        "O(1) Asym. 1C+7S\n[8-stream, matches O(L)!]",
        "O(L) 2-Track + B_S(t-1)\n[+0 params SOTA]",
        "+ Gated Attn (W_g ∈ Ctrl)\n[1× decode < 1.07!]",
    ]
    vals_b = [1.1011, 1.0985, 1.0950, 1.0933, 1.0839, 1.0837, 1.0790, 1.0685]
    cols_b = [INK3, "#7B8084", AMBER, GREEN, BLUE_L, GREEN, BLUE, INK]

    yb = np.arange(len(names_b))
    ax2.barh(yb, vals_b, height=0.62, color=cols_b)
    ax2.axvline(1.0950, color=AMBER, linestyle=":", lw=1.4, alpha=0.9)
    for i, v in enumerate(vals_b):
        ax2.text(v + 0.0008, i, f"{v:.4f}", va="center", fontsize=8.5,
                 fontweight="bold" if i in (3, 5, 6, 7) else "normal",
                 color=cols_b[i] if cols_b[i] != BLUE_L else BLUE)

    ax2.set_yticks(yb)
    ax2.set_yticklabels(names_b, fontsize=8.6)
    ax2.invert_yaxis()
    ax2.set_xlim(1.055, 1.113)
    ax2.set_xlabel("109-Task OLMES Macro BPB (↓, Lower is Better)")
    ax2.set_title("B. 1× Decode Frontier: O(L) 2-Track & O(1) 1C+KS", fontweight="bold", pad=10)
    style_ax(ax2)

    fig.tight_layout(w_pad=2.4)
    fig.savefig(OUT_DIR / "fig3_ablation_o1.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    make_fig1()
    make_fig2()
    make_fig3()
    print("Generated all 3 figures in:", OUT_DIR)
