"""Phase 9 figure: the four shipping lanes, compared by what the TARGET needs.

Renders fig-9-shipping-options.png (matplotlib grid): four ways to ship a tool
(console script / python -m / zipapp .pyz / frozen exe), each scored on four
questions — needs Python on the target? single file? bundles deps? artifact
size. Green cells mean "fewer assumptions about the target"; the lanes run from
top (assumes the most: a Python env) to bottom (assumes the least: nothing).
"""
from __future__ import annotations


def build(ctx):
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    c = ctx.colors
    grey = "#ECECEC"

    # Column headers (the four questions the reader asks about the target).
    cols = ["needs Python\non target?", "single\nfile?", "bundles\ndeps?", "artifact\nsize"]

    # One row per shipping lane. Each cell = (text, fill_color, text_color).
    # Green = the freeing / cheap property; grey = a cost/assumption; accent =
    # a caveat ("partial"); red = the expensive end.
    G = (c["success"], "white")
    N = (grey, c["ink"])
    A = (c["accent"], "white")
    R = (c["failure"], "white")

    lanes = [
        ("console script\nuv tool install / pipx",
         [("yes", *N), ("no", *N), ("yes\ninto its venv", *G), ("small", *G)]),
        ("python -m yourpkg",
         [("yes", *N), ("no", *N), ("no\ntarget installs", *N), ("tiny", *G)]),
        ("zipapp  tool.pyz",
         [("yes", *N), ("yes", *G), ("pure-Python\nonly", *A), ("small\nKBs", *G)]),
        ("frozen exe\nPyInstaller",
         [("no", *G), ("yes", *G), ("yes\neverything", *G), ("large\n10s of MB", *R)]),
    ]

    n_rows = len(lanes)
    n_cols = len(cols)
    cw, ch = 1.0, 1.0          # cell width / height
    label_w = 2.6              # left column holding the lane names
    bot = 0.9                  # bottom margin reserved for the caption

    fig, ax = plt.subplots(figsize=(9.2, 5.0))
    ax.set_xlim(0, label_w + n_cols * cw + 0.2)
    ax.set_ylim(0, bot + (n_rows + 1) * ch + 0.4)
    ax.axis("off")

    top = bot + (n_rows + 1) * ch

    # Column headers.
    for j, head in enumerate(cols):
        x = label_w + j * cw
        ax.text(x + cw / 2, top - 0.35, head, ha="center", va="center",
                color=c["ink"], fontsize=9, fontweight="bold")

    # Rows.
    for i, (lane, cells) in enumerate(lanes):
        y = top - ch - (i + 1) * ch
        # Lane label on the left.
        ax.text(label_w - 0.12, y + ch / 2, lane, ha="right", va="center",
                color=c["ink"], fontsize=9.5, fontfamily="monospace")
        for j, (text, fill, tcol) in enumerate(cells):
            x = label_w + j * cw
            ax.add_patch(Rectangle((x + 0.04, y + 0.06), cw - 0.08, ch - 0.12,
                                   facecolor=fill, edgecolor="white", linewidth=1.6))
            ax.text(x + cw / 2, y + ch / 2, text, ha="center", va="center",
                    color=tcol, fontsize=8.2, fontweight="bold")

    # Direction annotation down the left margin.
    ax.annotate("", xy=(0.2, bot + 0.1),
                xytext=(0.2, top - ch - 0.1),
                arrowprops=dict(arrowstyle="->", color=c["muted"], lw=2))
    ax.text(0.06, bot + n_rows * ch / 2, "assumes less\nabout the target",
            ha="center", va="center", rotation=90, color=c["muted"], fontsize=8)

    ax.text((label_w + n_cols * cw) / 2 + 0.1, 0.34,
            "green = fewer assumptions / cheaper · pick the highest lane the target can support",
            ha="center", va="center", color=c["ink"], fontsize=8.5, style="italic")

    ctx.save_fig(fig, "fig-9-shipping-options")
