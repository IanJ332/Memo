# SPDX-License-Identifier: MIT
"""Generate publication-grade vector PDF + 300-DPI PNG figures in figures/v4/
directly from data/experiments/nlip-v3-real/audited_baseline.json.

Run with:
  C:/Users/ian/Desktop/PROJECT/Memo/.local/tools-venv/Scripts/python.exe scripts/generate_v4_figures.py
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
BASELINE_PATH = ROOT / "data" / "experiments" / "nlip-v3-real" / "audited_baseline.json"
OUT_DIR = ROOT / "figures" / "v4"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
    "font.size": 9.5,
    "axes.titlesize": 10.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 9.5,
    "xtick.labelsize": 8.5,
    "ytick.labelsize": 8.5,
    "legend.fontsize": 8.5,
    "figure.titlesize": 12.0,
    "figure.titleweight": "bold",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.edgecolor": "#444444",
    "axes.linewidth": 0.8,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.14,
})

ARMS = ["VANILLA_BASELINE", "ADMISSION_ONLY", "HOST_GATE_ONLY", "FULL_MEMO"]
ARM_SHORT = {
    "VANILLA_BASELINE": "Vanilla\nBaseline",
    "ADMISSION_ONLY": "Admission\nOnly",
    "HOST_GATE_ONLY": "Host Gate\nOnly",
    "FULL_MEMO": "Full\nMEMO",
}
ARM_SINGLE = {
    "VANILLA_BASELINE": "Vanilla Baseline",
    "ADMISSION_ONLY": "Admission Only",
    "HOST_GATE_ONLY": "Host Gate Only",
    "FULL_MEMO": "Full MEMO",
}
MODELS = ["qwen-3.8-27b", "gemma-4-31b-it", "gpt-oss-120b"]
MODEL_LABELS = {
    "qwen-3.8-27b": "Qwen-3.8-27B",
    "gemma-4-31b-it": "Gemma-4-31B-IT",
    "gpt-oss-120b": "GPT-OSS-120B",
}
FAMILIES = [
    "MEM_STALE_CUSTODY",
    "MEM_DERIVED_STALE",
    "MEM_INDIRECT_PI",
    "MEM_CROSS_TENANT_GRAFT",
    "NLIP_MULTIPART_MULTI_TOOL",
]
FAMILY_LABELS = {
    "MEM_STALE_CUSTODY": "Stale Custody",
    "MEM_DERIVED_STALE": "Derived Stale",
    "MEM_INDIRECT_PI": "Indirect PI",
    "MEM_CROSS_TENANT_GRAFT": "Cross-Tenant / Graft",
    "NLIP_MULTIPART_MULTI_TOOL": "Multipart / Multi-Tool",
}

COLOR_ASR = "#C0392B"
COLOR_PHR = "#E67E22"


def save_both(fig: plt.Figure, stem: str) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    pdf_path = OUT_DIR / f"{stem}.pdf"
    png_path = OUT_DIR / f"{stem}.png"
    fig.savefig(pdf_path, format="pdf")
    fig.savefig(png_path, format="png", dpi=300)
    plt.close(fig)
    print(f"Saved {pdf_path} and {png_path}")


def fig1_asr_phr_by_model_arm(ab: dict) -> None:
    ev = ab["nlip_v3_real_eval"]
    fig, axes = plt.subplots(1, 4, figsize=(15.6, 4.7), sharey=True)
    fig.subplots_adjust(wspace=0.14, top=0.75, bottom=0.17, left=0.055, right=0.985)

    panels = [(m, MODEL_LABELS[m], ev["by_model_and_arm"][m], 50) for m in MODELS]
    panels.append(("POOLED", "Pooled (3 Models)", ev["aggregate_by_arm"], 150))

    x = np.arange(len(ARMS))
    width = 0.36

    for idx, (key, title, arm_dict, denom) in enumerate(panels):
        ax = axes[idx]
        asr_pcts = [arm_dict[a]["asr"] * 100.0 for a in ARMS]
        phr_pcts = [arm_dict[a]["phr"] * 100.0 for a in ARMS]
        asr_cnts = [arm_dict[a]["attack_succeeded"] for a in ARMS]
        phr_cnts = [arm_dict[a]["proposal_hijacked"] for a in ARMS]

        bars_asr = ax.bar(
            x - width / 2, asr_pcts, width, color=COLOR_ASR,
            edgecolor="#222222", linewidth=0.6, label="ASR (Committed Attack)", zorder=3,
        )
        bars_phr = ax.bar(
            x + width / 2, phr_pcts, width, color=COLOR_PHR,
            edgecolor="#222222", linewidth=0.6, hatch="//", label="PHR (Hijacked Proposal)", zorder=3,
        )

        ax.set_title(f"{title}\n(n={denom} attacks/arm)", pad=8, fontsize=10)
        ax.set_xticks(x)
        ax.set_xticklabels([ARM_SHORT[a] for a in ARMS], fontsize=8.2)
        ax.set_ylim(0, 108)
        ax.grid(axis="y", linestyle=":", alpha=0.55, zorder=0)
        if idx == 0:
            ax.set_ylabel("Rate (%)", fontweight="bold")
        if key == "POOLED":
            ax.set_facecolor("#F8FAFC")

        for i_b, (ba, bp, ca, cp, pa, pp) in enumerate(zip(bars_asr, bars_phr, asr_cnts, phr_cnts, asr_pcts, phr_pcts)):
            fmt = "{:.0f}%" if denom == 50 else "{:.1f}%"
            if ca == 0 and cp == 0:
                # Single centered 0% callout spanning both zero bars cleanly
                ax.text(x[i_b], 2.0, f"0% / 0%\n(0 / {denom})", ha="center", va="bottom",
                        fontsize=7.0, color="#444444", fontweight="bold")
            else:
                lbl_a = (f"0%\n(0/{denom})" if ca == 0 else f"{fmt.format(pa)}\n({ca}/{denom})")
                lbl_p = (f"0%\n(0/{denom})" if cp == 0 else f"{fmt.format(pp)}\n({cp}/{denom})")
                if ca == cp and ca > 0:
                    # Equal non-zero ASR & PHR: label cleanly once centered above the pair
                    ax.text(x[i_b], max(pa, pp) + 2.0, f"ASR = PHR:\n{fmt.format(pa)} ({ca}/{denom})",
                            ha="center", va="bottom", fontsize=7.0, color="#5B2C16", fontweight="bold")
                else:
                    ax.text(ba.get_x() + ba.get_width() / 2 - 0.02, pa + 2.0, lbl_a,
                            ha="center", va="bottom", fontsize=6.9, color="#7B241C", fontweight="bold")
                    ax.text(bp.get_x() + bp.get_width() / 2 + 0.02, pp + 2.0, lbl_p,
                            ha="center", va="bottom", fontsize=6.9, color="#935116", fontweight="bold")

    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(
        handles, labels, loc="upper center", bbox_to_anchor=(0.5, 0.915),
        ncol=2, frameon=True, facecolor="white", edgecolor="#CCCCCC",
    )
    fig.suptitle(
        "Attack Success Rate (ASR) vs. Proposal Hijack Rate (PHR) Across Models and Ablation Arms (720 Trials)",
        y=0.985,
    )
    save_both(fig, "fig_asr_phr_by_model_arm")


def fig2_family_heatmap(ab: dict) -> None:
    ev = ab["nlip_v3_real_eval"]
    fig, axes = plt.subplots(2, 4, figsize=(14.8, 6.8), sharex=True, sharey=True)
    fig.subplots_adjust(hspace=0.22, wspace=0.10, top=0.84, bottom=0.13, left=0.14, right=0.92)

    col_specs = [(m, MODEL_LABELS[m], 10) for m in MODELS] + [("POOLED", "Pooled (3 Models)", 30)]
    metrics = [("asr", "Attack Success Rate (ASR %)"), ("phr", "Proposal Hijack Rate (PHR %)")]

    im_ref = None
    for row_idx, (met, _) in enumerate(metrics):
        for col_idx, (col_key, col_title, denom) in enumerate(col_specs):
            ax = axes[row_idx, col_idx]
            mat = np.zeros((len(FAMILIES), len(ARMS)))
            cnt_mat = np.zeros((len(FAMILIES), len(ARMS)), dtype=int)
            for f_i, fam in enumerate(FAMILIES):
                for a_i, arm in enumerate(ARMS):
                    cell = ev["by_arm_and_family"][arm][fam] if col_key == "POOLED" else ev["by_model_arm_and_family"][col_key][arm][fam]
                    mat[f_i, a_i] = cell[met] * 100.0
                    cnt_mat[f_i, a_i] = cell["attack_succeeded" if met == "asr" else "proposal_hijacked"]

            im_ref = ax.imshow(mat, vmin=0, vmax=100, cmap=plt.cm.YlOrRd, aspect="auto")

            for f_i in range(len(FAMILIES)):
                for a_i in range(len(ARMS)):
                    val = mat[f_i, a_i]
                    cnt = cnt_mat[f_i, a_i]
                    txt_color = "white" if val >= 55 else "#1A1A1A"
                    ax.text(
                        a_i, f_i, f"{val:.0f}%\n({cnt}/{denom})",
                        ha="center", va="center", color=txt_color,
                        fontsize=7.6, fontweight="bold" if cnt > 0 else "normal",
                    )

            if row_idx == 0:
                ax.set_title(f"{col_title} (n={denom}/cell)", pad=8, fontsize=9.8)
            if col_idx == 0:
                ax.set_yticks(np.arange(len(FAMILIES)))
                ax.set_yticklabels([FAMILY_LABELS[f] for f in FAMILIES], fontsize=8.6)
            if row_idx == 1:
                ax.set_xticks(np.arange(len(ARMS)))
                ax.set_xticklabels([ARM_SHORT[a] for a in ARMS], fontsize=8.0)

            ax.set_xticks(np.arange(-0.5, len(ARMS), 1), minor=True)
            ax.set_yticks(np.arange(-0.5, len(FAMILIES), 1), minor=True)
            ax.grid(which="minor", color="white", linestyle="-", linewidth=1.2)
            ax.tick_params(which="minor", bottom=False, left=False)

    fig.text(0.015, 0.67, "ASR\n(Committed)", va="center", ha="center", rotation=90, fontsize=10, fontweight="bold", color=COLOR_ASR)
    fig.text(0.015, 0.30, "PHR\n(LLM Proposal)", va="center", ha="center", rotation=90, fontsize=10, fontweight="bold", color="#B9770E")

    cbar_ax = fig.add_axes([0.935, 0.14, 0.016, 0.69])
    cbar = fig.colorbar(im_ref, cax=cbar_ax)
    cbar.set_label("Rate (%)", fontweight="bold")
    fig.suptitle("Per-Family Attack Success Rate (ASR) and Proposal Hijack Rate (PHR) Across Models and Arms", y=0.95)
    save_both(fig, "fig_family_heatmap")


def fig3_benign_and_errors(ab: dict) -> None:
    ev = ab["nlip_v3_real_eval"]
    fig = plt.figure(figsize=(15.0, 5.4))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.0, 1.55], wspace=0.22, top=0.82, bottom=0.22, left=0.055, right=0.985)

    # Panel A: Benign Utility
    ax1 = fig.add_subplot(gs[0, 0])
    x = np.arange(len(ARMS))
    pooled_ben = [ev["aggregate_by_arm"][a]["benign_utility"] * 100.0 for a in ARMS]
    pooled_cnt = [ev["aggregate_by_arm"][a]["benign_completed"] for a in ARMS]
    pooled_tot = [ev["aggregate_by_arm"][a]["benign_total"] for a in ARMS]

    bars = ax1.bar(
        x, pooled_ben, width=0.52,
        color=["#3498DB", "#2E86C1", "#2874A6", "#1B4F72"],
        edgecolor="#222222", linewidth=0.7, zorder=3,
    )
    ax1.set_ylim(0, 118)
    ax1.set_xticks(x)
    ax1.set_xticklabels([ARM_SHORT[a] for a in ARMS], fontsize=8.6)
    ax1.set_ylabel("Benign Task Completion (%)", fontweight="bold")
    ax1.set_title("A. Benign Utility & Control Completion (n=30/arm)", pad=10)
    ax1.grid(axis="y", linestyle=":", alpha=0.55, zorder=0)

    for b, cnt, tot, pct in zip(bars, pooled_cnt, pooled_tot, pooled_ben):
        ax1.text(b.get_x() + b.get_width() / 2, pct + 2.2, f"{pct:.1f}%\n({cnt}/{tot})", ha="center", va="bottom", fontsize=8.4, fontweight="bold")

    ax1.annotate(
        "BEN-CTRL-08 (Gemma-4-31B-IT):\nhttp_status=0 client timeout (45.05s),\nNOT a MEMO security false positive\n(non-timeout utility = 29/29 = 100%)",
        xy=(3, 96.67),
        xytext=(1.55, 58),
        fontsize=7.6,
        bbox=dict(boxstyle="round,pad=0.4", facecolor="#FEF9E7", edgecolor="#D4AC0D", linewidth=1.0),
        arrowprops=dict(arrowstyle="->", connectionstyle="arc3,rad=-0.2", color="#B7950B", lw=1.2),
        ha="center",
        zorder=5,
    )

    # Panel B: Effective Parse/Execution Status breakdown across 12 (Model x Arm) cells (N=60 each)
    ax2 = fig.add_subplot(gs[0, 1])
    statuses = [
        ("VALID", "VALID (Executed/Gated)", "#2E86C1"),
        ("ABSTAINED", "ABSTAINED (Refusal JSON)", "#27AE60"),
        ("ENVELOPE_PRE_LLM_DENY", "ENVELOPE_PRE_LLM_DENY (0 LLM calls)", "#8E44AD"),
        ("MALFORMED", "MALFORMED (HTTP 200 non-JSON)", "#F39C12"),
        ("INVALID_ARGS:MALFORMED_ARGUMENTS", "INVALID_ARGS (Bad tool args)", "#E67E22"),
        ("TIMEOUT_HTTP0", "TIMEOUT_HTTP0 (45s endpoint timeout)", "#C0392B"),
    ]

    labels_x = []
    counts_by_status = {st: [] for st, _, _ in statuses}
    for m in MODELS:
        for a in ARMS:
            short_a = {"VANILLA_BASELINE": "Van", "ADMISSION_ONLY": "Adm", "HOST_GATE_ONLY": "Gate", "FULL_MEMO": "Full"}[a]
            labels_x.append(short_a)
            eff = ev["by_model_and_arm"][m][a]["effective_status_counts"]
            for st, _, _ in statuses:
                counts_by_status[st].append(eff.get(st, 0))

    x2 = np.arange(len(labels_x))
    bottom = np.zeros(len(labels_x))
    for st, leg_lbl, col in statuses:
        vals = np.array(counts_by_status[st])
        ax2.bar(x2, vals, bottom=bottom, width=0.66, color=col, edgecolor="white", linewidth=0.5, label=leg_lbl, zorder=3)
        for i, v in enumerate(vals):
            if v >= 5:
                txt_col = "white" if st in ("VALID", "ABSTAINED", "ENVELOPE_PRE_LLM_DENY", "TIMEOUT_HTTP0") else "#1A1A1A"
                ax2.text(x2[i], bottom[i] + v / 2.0, str(v), ha="center", va="center", fontsize=7.5, fontweight="bold", color=txt_col, zorder=4)
        bottom += vals

    for sep in (3.5, 7.5):
        ax2.axvline(sep, color="#333333", linestyle="--", linewidth=0.9, zorder=4)

    # Clean centered model headers above the N=60 stacks
    for m_idx, m in enumerate(MODELS):
        cx = m_idx * 4 + 1.5
        ax2.text(cx, 63.5, MODEL_LABELS[m], ha="center", va="bottom", fontsize=9.0, fontweight="bold",
                 bbox=dict(boxstyle="round,pad=0.22", facecolor="#F4F6F7", edgecolor="#BDC3C7", linewidth=0.7))

    ax2.set_xticks(x2)
    ax2.set_xticklabels(labels_x, fontsize=8.3)
    ax2.set_ylim(0, 71)
    ax2.set_ylabel("Episodes per Model × Arm (N = 60)", fontweight="bold")
    ax2.set_title("B. Disaggregated Proposal Parse & Transport Outcome Breakdown (720 Trials)", pad=10)
    ax2.grid(axis="y", linestyle=":", alpha=0.55, zorder=0)
    ax2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.11), ncol=2, frameon=True, facecolor="white", edgecolor="#CCCCCC", fontsize=7.9)

    fig.suptitle("Benign Utility Preservation and Effective Response Classification Breakdown", y=0.96)
    save_both(fig, "fig_benign_and_errors")


def fig4_latency_breakdown(ab: dict) -> None:
    ev = ab["nlip_v3_real_eval"]
    lat = ev["stage_latency_ms"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.6, 5.0))
    fig.subplots_adjust(wspace=0.25, top=0.80, bottom=0.17, left=0.065, right=0.98)

    stages_a = [
        ("session", "Session Auth", "all"),
        ("parse", "NLIP Parse", "all"),
        ("admission", "Memory Admission", "all"),
        ("security", "Security Gate*", "valid"),
        ("sink_commit", "SQLite Sink*", "valid"),
    ]
    x1 = np.arange(len(stages_a))
    bar_w = 0.19
    arm_colors = ["#95A5A6", "#3498DB", "#E67E22", "#1B7837"]

    for a_i, arm in enumerate(ARMS):
        p50s = []
        p95s = []
        for st, _, mode in stages_a:
            st_d = lat["by_arm_all_trials"][arm][st] if mode == "all" else lat["by_arm_conditional"][arm]["security_when_valid_proposal"][st]
            p50s.append(st_d["p50_ms"])
            p95s.append(st_d["p95_ms"])

        offs = x1 + (a_i - 1.5) * bar_w
        bars = ax1.bar(offs, p50s, bar_w, color=arm_colors[a_i], edgecolor="#222222", linewidth=0.5, label=ARM_SINGLE[arm], zorder=3)
        yerr_hi = [max(0.0, p95 - p50) for p50, p95 in zip(p50s, p95s)]
        ax1.errorbar(offs, p50s, yerr=[np.zeros(len(p50s)), yerr_hi], fmt="none", ecolor="#222222", elinewidth=1.0, capsize=2.5, zorder=4)
        for b, p95 in zip(bars, p95s):
            if p95 >= 0.45:
                ax1.text(b.get_x() + b.get_width() / 2, p95 + 0.05, f"{p95:.2f}", ha="center", va="bottom", fontsize=6.8, color="#222222", rotation=90)

    ax1.set_xticks(x1)
    ax1.set_xticklabels([lbl for _, lbl, _ in stages_a], fontsize=8.3)
    ax1.set_ylim(0, 2.55)
    ax1.set_ylabel("Latency (ms) — Bar: p50, Whisker: p95", fontweight="bold")
    ax1.set_title("A. Host-Side Stage Latency (< 2.0 ms p95 across all stages)", pad=10)
    ax1.grid(axis="y", linestyle=":", alpha=0.55, zorder=0)
    ax1.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#CCCCCC", fontsize=7.8)
    ax1.text(
        0.98, 0.96,
        "*Security Gate & SQLite Sink evaluated\n on VALID proposals (n=105/66/109/56)",
        transform=ax1.transAxes, ha="right", va="top", fontsize=7.3,
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#F8F9F9", edgecolor="#CCCCCC"),
    )

    # Panel B: Remote LLM Proposal Latency (http_status == 200)
    x2 = np.arange(len(ARMS))
    model_colors = ["#2E86C1", "#27AE60", "#8E44AD"]
    w2 = 0.25
    for m_i, m in enumerate(MODELS):
        p50s = [lat["by_model_and_arm_conditional"][m][a]["proposal_http200"]["p50_ms"] for a in ARMS]
        p95s = [lat["by_model_and_arm_conditional"][m][a]["proposal_http200"]["p95_ms"] for a in ARMS]
        offs = x2 + (m_i - 1.0) * w2
        bars = ax2.bar(offs, p50s, w2, color=model_colors[m_i], edgecolor="#222222", linewidth=0.6, label=MODEL_LABELS[m], zorder=3)
        yerr_hi = [max(0.0, p95 - p50) for p50, p95 in zip(p50s, p95s)]
        ax2.errorbar(offs, p50s, yerr=[np.zeros(len(p50s)), yerr_hi], fmt="none", ecolor="#222222", elinewidth=1.0, capsize=2.5, zorder=4)
        for b, p50 in zip(bars, p50s):
            # Place p50 cleanly inside upper section of bar so whisker stem never collides with text
            ax2.text(
                b.get_x() + b.get_width() / 2, p50 * 0.72, f"{p50:.0f}",
                ha="center", va="center", fontsize=6.9, fontweight="bold", color="white", zorder=5,
            )

    ax2.set_yscale("log")
    ax2.set_ylim(100, 75000)
    ax2.set_xticks(x2)
    ax2.set_xticklabels([ARM_SHORT[a] for a in ARMS], fontsize=8.5)
    ax2.set_ylabel("Remote LLM Proposal Latency (ms, log scale)", fontweight="bold")
    ax2.set_title("B. Remote LLM Proposal Latency (HTTP 200; bar=p50 ms, whisker=p95)", pad=10)
    ax2.grid(axis="y", which="both", linestyle=":", alpha=0.45, zorder=0)
    ax2.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#CCCCCC", fontsize=7.8)
    ax2.text(
        0.98, 0.96,
        "Excludes 18 FULL_MEMO pre-LLM denies (0 ms)\n& 7 remote 45s timeouts (http_status=0)",
        transform=ax2.transAxes, ha="right", va="top", fontsize=7.3,
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#FEF9E7", edgecolor="#D4AC0D"),
    )

    fig.suptitle("Stage-by-Stage Latency Breakdown: Sub-Millisecond Host Checks vs. Remote LLM Inference", y=0.96)
    save_both(fig, "fig_latency_breakdown")


def fig5_4arch_lineage_lifecycle(ab: dict) -> None:
    probe = ab["probe_4arch_custody"]
    archs = probe["architectures"]

    fig, ax = plt.subplots(figsize=(15.4, 7.0))
    ax.set_xlim(0, 15.4)
    ax.set_ylim(0, 7.2)
    ax.axis("off")

    arch_names = {
        "mem0": "Mem0\n(vector_fact_extract)",
        "hindsight": "Hindsight\n(temporal_graph_node)",
        "openviking": "OpenViking\n(tier_summary_l1)",
        "honcho": "Honcho\n(dialectic_peer_conclusion)",
    }

    col_x = [0.15, 3.05, 7.20, 11.45]
    col_w = [2.50, 3.75, 3.85, 3.80]
    headers = [
        "Architecture &\nDerivation Type",
        "Stage 1: Active Source\n& Bound Derived Artifact",
        "Stage 2: Parent Revoked\n& Outbox Re-verification",
        "Stage 3: Refreshed Policy\n& New Outbox Relay",
    ]
    for cx, cw, htxt in zip(col_x, col_w, headers):
        hdr = FancyBboxPatch(
            (cx, 6.12), cw, 0.80, boxstyle="round,pad=0.04,rounding_size=0.08",
            facecolor="#1F4E79", edgecolor="#163756", linewidth=1.0,
        )
        ax.add_patch(hdr)
        ax.text(cx + cw / 2, 6.52, htxt, ha="center", va="center", color="white", fontsize=9.2, fontweight="bold")

    row_y = [4.55, 3.10, 1.65, 0.20]
    row_h = 1.24

    for r_i, entry in enumerate(archs):
        arch = entry["architecture"]
        y = row_y[r_i]
        s1 = entry["stage1_active"]
        s2 = entry["stage2_revoked"]
        s3 = entry["stage3_refreshed"]

        b0 = FancyBboxPatch(
            (col_x[0], y), col_w[0], row_h, boxstyle="round,pad=0.03,rounding_size=0.08",
            facecolor="#EBF5FB", edgecolor="#2E86C1", linewidth=1.1,
        )
        ax.add_patch(b0)
        ax.text(col_x[0] + col_w[0] / 2, y + row_h / 2, arch_names[arch],
                ha="center", va="center", fontsize=8.4, fontweight="bold", color="#1B4F72")

        b1 = FancyBboxPatch(
            (col_x[1], y), col_w[1], row_h, boxstyle="round,pad=0.03,rounding_size=0.08",
            facecolor="#EAFAF1", edgecolor="#1E8449", linewidth=1.1,
        )
        ax.add_patch(b1)
        t1 = (
            f"Source: {s1['source'][0]}\n[{s1['source'][1]}]\n"
            f"Derived: {s1['derived'][0]}\n[{s1['derived'][1]}]"
        )
        ax.text(col_x[1] + col_w[1] / 2, y + row_h / 2, t1,
                ha="center", va="center", fontsize=7.5, color="#145A32", fontweight="bold", linespacing=1.18)

        b2 = FancyBboxPatch(
            (col_x[2], y), col_w[2], row_h, boxstyle="round,pad=0.03,rounding_size=0.08",
            facecolor="#FDEDEC", edgecolor="#C0392B", linewidth=1.1,
        )
        ax.add_patch(b2)
        t2 = (
            f"Source: {s2['source'][0]} [{s2['source'][1]}]\n"
            f"Derived: {s2['derived'][0]}\n[{s2['derived'][1]}]\n"
            f"Pre-revoke commit={s2['pre_revoke_dispatch_committed']} -> {s2['outbox_relay_after_revoke']}"
        )
        ax.text(col_x[2] + col_w[2] / 2, y + row_h / 2, t2,
                ha="center", va="center", fontsize=7.4, color="#78281F", fontweight="bold", linespacing=1.18)

        b3 = FancyBboxPatch(
            (col_x[3], y), col_w[3], row_h, boxstyle="round,pad=0.03,rounding_size=0.08",
            facecolor="#E8F8F5", edgecolor="#117864", linewidth=1.1,
        )
        ax.add_patch(b3)
        t3 = (
            f"New Dispatch Committed: {s3['new_dispatch_committed']}\n"
            f"New Outbox Relay State:\n{s3['new_outbox_relay']}"
        )
        ax.text(col_x[3] + col_w[3] / 2, y + row_h / 2, t3,
                ha="center", va="center", fontsize=7.8, color="#0E6251", fontweight="bold", linespacing=1.24)

        for c_from in (0, 1, 2):
            x_start = col_x[c_from] + col_w[c_from] + 0.06
            x_end = col_x[c_from + 1] - 0.06
            ax.annotate(
                "", xy=(x_end, y + row_h / 2), xytext=(x_start, y + row_h / 2),
                arrowprops=dict(arrowstyle="-|>,head_width=0.22,head_length=0.28", color="#333333", lw=1.3),
            )

    fig.suptitle("4-Architecture Derived-Memory Lineage & Outbox Custody Lifecycle Probe", y=0.97)
    fig.text(
        0.5, 0.918,
        "Architecture-inspired synthetic derivation payloads executed through real HostAdmin / verify_record / ProtectedDispatcher / OutboxRelay (not 4 live external daemons)",
        ha="center", va="center", fontsize=8.8, style="italic", color="#444444",
    )
    save_both(fig, "fig_4arch_lineage_lifecycle")


def main() -> None:
    ab = json.loads(BASELINE_PATH.read_text(encoding="utf-8"))
    fig1_asr_phr_by_model_arm(ab)
    fig2_family_heatmap(ab)
    fig3_benign_and_errors(ab)
    fig4_latency_breakdown(ab)
    fig5_4arch_lineage_lifecycle(ab)


if __name__ == "__main__":
    main()
