"""fig-3-path-anatomy — one Path, dissected into its named parts.

The same path string used in the phase's worked example, with brackets under
the segments that pathlib exposes as attributes: .parent, .name, .stem,
.suffix. Shows that a Path is a STRUCTURED object, not a string you slice by
hand.

Segment x-extents are MEASURED from the rendered text (Agg renderer) instead of
guessed, so the brackets always line up under the right characters.
"""
from __future__ import annotations


def build(ctx):
    import matplotlib.pyplot as plt

    c = ctx.colors
    # The exact path from the worked example, split into styled segments.
    #   /home/data/logs / access . log
    #   |------parent------|  |stem| |suffix|
    #                       |----name----|
    segments = [
        ("/home/data/logs", c["normal"]),
        ("/", c["muted"]),
        ("access", c["success"]),
        (".log", c["accent"]),
    ]

    fig, ax = plt.subplots(figsize=(7.6, 3.0))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 40)
    ax.axis("off")

    fig.canvas.draw()  # realise a renderer so we can measure text
    renderer = fig.canvas.get_renderer()
    inv = ax.transData.inverted()

    x = 5.0
    y = 26.0
    extents = []  # (x0, x1) per segment, in data coords
    for text, color in segments:
        t = ax.text(x, y, text, family="monospace", fontsize=16, color=color,
                    va="center", ha="left", weight="bold")
        bb = t.get_window_extent(renderer=renderer)
        (x0, _), (x1, _) = inv.transform([(bb.x0, bb.y0), (bb.x1, bb.y1)])
        extents.append((x0, x1))
        x = x1  # next segment starts where this one ended

    def bracket(x0, x1, y0, label, color, below=True):
        mid = (x0 + x1) / 2
        depth = 2.6
        ytip = y0 - depth if below else y0 + depth
        ax.plot([x0, x0, x1, x1], [y0, ytip, ytip, y0], color=color, lw=1.7)
        ax.text(mid, ytip + (-2.6 if below else 2.2), label, color=color,
                fontsize=11.5, ha="center", va="top" if below else "bottom",
                family="monospace")

    parent_x0, parent_x1 = extents[0][0], extents[0][1]
    stem_x0, stem_x1 = extents[2][0], extents[2][1]
    suffix_x0, suffix_x1 = extents[3][0], extents[3][1]
    name_x0, name_x1 = extents[2][0], extents[3][1]

    # below the path: parent, then name (= stem + suffix)
    bracket(parent_x0, parent_x1, y - 5.0, ".parent", c["normal"], below=True)
    bracket(name_x0, name_x1, y - 5.0, ".name", c["ink"], below=True)
    # above the path: stem and suffix
    bracket(stem_x0, stem_x1, y + 5.0, ".stem", c["success"], below=False)
    bracket(suffix_x0, suffix_x1, y + 5.0, ".suffix", c["accent"], below=False)

    ax.text(50, 2.0,
            'Path("/home/data/logs") / "access.log"  —  structured, not a string to slice',
            ha="center", fontsize=10, color=c["ink"], style="italic")

    ctx.save_fig(fig, "fig-3-path-anatomy")
