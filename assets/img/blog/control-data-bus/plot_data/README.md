# Harvard Residuals Blog — Plotting Data & Visual Guide

This directory contains all structured experimental data and reference plotting code needed to generate or polish figures for:
- Blog post: `_posts/2026-12-15-control-data-bus-zh.html`
- Figure output directory: `assets/img/blog/control-data-bus/`

## 1. Files in This Directory

- **`all_plot_data.json`** (self-contained, ~41 KB): Every table, internal weight audit, palette definition, and full step-by-step `eval/nll` validation curve exported directly from training runs (`p14-*` and `p15-*`). No external cluster paths needed.
- **`generate_blog_figures_ref.py`**: Earlier matplotlib script used for initial drafts (`fig1_cka_probe.png`, `fig2_scaling_loss.png`, `fig3_ablation_o1.png`). **Note**: some labels inside this older script still contain legacy internal names (`1-Pass`, `2-Track`, `ALF`, `u50`) — please replace all labels using the locked terminology below when redrawing!
- Color palette references in parent directory: `../color.png` and `../inkling_color.png`.

## 2. Visual & Typography Spec

- **Editorial Style**: Inspired by `antigravity.google/blog` — ultra-clean white canvas (`#FFFFFF`), thin neutral spines (top/right hidden), subtle dashed gridlines (`#E5E7EB`), generous whitespace, crisp typography, no clutter.
- **Display Width**: Figures sit inside `<figure class="wide">` (`max-width: 880px` over a `640px` prose column). Preferred export: **vector `.svg`** (or `300 dpi` `.png` with `figsize ~ (12, 4.4–4.8)` for 2-panel figures).
- **Locked Color Palette** (also stored in `all_plot_data.json["palette"]`):
  - **Data Bus ($B_D$) / Harvard primary**: Cobalt Blue `#2454C6` (light `#6B93E8`)
  - **Control Bus ($B_C$)**: Electric Violet `#5B43D6` (light `#8A77E8`)
  - **Baselines (Von Neumann / Std Transformer / Std iHC)**: Muted Slate `#74899D` and Jet Charcoal `#1C1D20`
  - **Negative control / degradation**: Deep Red `#B3261E`
  - **Secondary highlight**: Teal `#1F6E5C`
  - **Card / Callout tint**: `#F5F7FA`

## 3. Locked Terminology (Strictly Follow in All Labels & Legends)

- **USE**:
  - `Harvard Residuals`, `Harvard AttnRes`, `Harvard HC (1C+3S)`, `Harvard HC (1C+7S)`
  - `Block AttnRes`, `Std Transformer`, `Std 4-Stream iHC`
  - `Control Bus ($B_C$)`, `Data Bus ($B_D$)`
  - `Q, K, G, W_gate, W_router` (Control) vs `V, W_up` (Data)
  - `Latent Feedback` (in Section 4 & 5.2)
- **DO NOT USE** (legacy internal shorthand — removed from the blog):
  - `1-Pass`, `2-Track`, `5-Role`, `6-Role`, `ALF`, `u50`, `u100`, `Loom`, `B_S`, `B_P`, `W_g`, `full_grad`, `MidLoop`

## 4. Figure Inventory & Data Mapping (`all_plot_data.json`)

| Target File in `../` | Blog Section | Data Keys in `all_plot_data.json` | Status |
| :--- | :--- | :--- | :--- |
| `fig0_harvard_residuals.svg` | Sec 1 (Fig 1) | Architecture diagram (Von Neumann Single Bus vs Harvard Control/Data Buses) | Draft SVG already in `../` |
| `fig1_cka_probe.png` (or `.svg`) | Sec 1 (Fig 2) | `fig1_probe` (`panel_a_attention_linear_cka_with_h0` & `panel_b_swiglu_ffn_h0_weight_pct`) | **100% Final data** — clean up `1-Pass` label! |
| `fig2_scaling_loss.png` (or `.svg`) | Sec 3 (Fig 3) | `table2_dense_scaling_tpp50` + `eval_curves` (`p14-60m-*`, `p14-134m-*`, `p14-271m-*`, `p14-778m-*`) | `60M/134M/271M` + `778M Block AttnRes` final; `778M Harvard AttnRes` at step `62k/64.8k` (`step 60k: 2.0785 vs 2.0916`); `778M Std Trans` running |
| `fig3_ablation_o1.png` (or `.svg`) | Sec 2 & 5 (Fig 4) | `table1_factorial_2x2_134m`, `table4_o1_standard_tpp50`, `table5_o1_latent_feedback_134m` | **100% Final data!** Note: `table4_o1_standard_tpp50` (`60M → 271M` `Std 4-Stream iHC` vs `Harvard HC 1C+3S`) is now **100% complete** — strongly recommended to plot `O(1)` 4-stream scaling (`iHC` vs `Harvard HC 1C+3S` vs `Harvard AttnRes`)! |
| *(Optional)* `fig_harvard_hc_arch.svg` | Sec 5 | Architecture diagram for $O(1)$ `Harvard HC (1C + KS)`: 1 Control stream computing all gates, $K$ unidirectional read-only Storage slots + additive $h_0$ anchor | New figure opportunity |
| *(Optional)* `fig_moe_curves.png` | Sec 6 | `table6_moe` + `eval_curves` (`p15-moe-1b-*`) | `1.0B Block AttnRes` final (`2.2203 / 0.9792`); other MoE runs still training |
