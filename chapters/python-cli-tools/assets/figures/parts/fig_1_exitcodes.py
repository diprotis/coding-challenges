"""Phase 1 figure: how the shell branches on an exit code.

Renders fig-1-exitcodes.png (matplotlib): a truth table showing that `A && B`
runs B only when A exits 0, while `A || B` runs B only when A exits non-zero.
Uses the exact codes 0/1/2 from the phase's worked example (0 success,
1 general error, 2 usage error).
"""
from __future__ import annotations


def build(ctx):
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    c = ctx.colors
    skipped_fill = "#ECECEC"

    # Columns: the three exit codes from the worked example.
    codes = [
        ("exit 0", "success", c["success"]),
        ("exit 1", "general error", c["failure"]),
        ("exit 2", "usage error", c["accent"]),
    ]
    # Rows: the two shell operators, and whether B runs for each code.
    rows = [
        ("A && B", "run B only if A succeeded", [True, False, False]),
        ("A || B", "run B only if A failed", [False, True, True]),
    ]

    fig, ax = plt.subplots(figsize=(7.4, 3.3))
    ax.set_xlim(0, 4.2)
    ax.set_ylim(0, 3.35)
    ax.axis("off")

    # Column headers = exit codes, coloured by role.
    for j, (code, meaning, col) in enumerate(codes):
        x = 1.1 + j
        ax.add_patch(Rectangle((x, 2.5), 1.0, 0.72, facecolor=col,
                               edgecolor="white", linewidth=1.5))
        ax.text(x + 0.5, 2.98, code, ha="center", va="center",
                color="white", fontsize=12, fontweight="bold")
        ax.text(x + 0.5, 2.68, meaning, ha="center", va="center",
                color="white", fontsize=8)

    # Rows: operator label + one cell per code.
    for i, (op, desc, runs) in enumerate(rows):
        y = 1.55 - i * 0.9
        ax.text(1.02, y + 0.4, op, ha="right", va="center",
                color=c["ink"], fontsize=13, fontfamily="monospace",
                fontweight="bold")
        ax.text(1.02, y + 0.08, desc, ha="right", va="center",
                color=c["muted"], fontsize=7.5)
        for j, runs_here in enumerate(runs):
            x = 1.1 + j
            fill = c["success"] if runs_here else skipped_fill
            label = "B runs" if runs_here else "B skipped"
            tcol = "white" if runs_here else c["muted"]
            ax.add_patch(Rectangle((x + 0.05, y + 0.05), 0.9, 0.7,
                                   facecolor=fill, edgecolor="white",
                                   linewidth=1.5))
            ax.text(x + 0.5, y + 0.4, label, ha="center", va="center",
                    color=tcol, fontsize=10, fontweight="bold")

    ax.text(2.6, 0.18,
            "the shell reads $? after A: 0 means success, any non-zero means failure",
            ha="center", va="center", color=c["ink"], fontsize=8.5,
            style="italic")

    ctx.save_fig(fig, "fig-1-exitcodes")
