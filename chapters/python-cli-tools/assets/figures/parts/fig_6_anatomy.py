"""Phase 6 figure: an annotated anatomy of the real ccwc pyproject.toml.

Renders fig-6-anatomy.png (matplotlib): the exact 16 lines of
challenges/01-wc/pyproject.toml, with the three tables grouped and colour-coded —
[project] = WHO (metadata), [project.scripts] = the command, [build-system]+[tool.hatch]
= HOW to build. Tokens are verbatim from the repo file so the reader can diff by eye.
"""
from __future__ import annotations


def build(ctx):
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    c = ctx.colors

    # Verbatim from challenges/01-wc/pyproject.toml (blank lines kept for grouping).
    lines = [
        "[project]",
        'name = "ccwc"',
        'version = "0.1.0"',
        'description = "Coding Challenges wc — build your own wc tool"',
        'requires-python = ">=3.12"',
        "dependencies = []",
        "",
        "[project.scripts]",
        'ccwc = "ccwc.cli:main"',
        "",
        "[build-system]",
        'requires = ["hatchling"]',
        'build-backend = "hatchling.build"',
        "",
        "[tool.hatch.build.targets.wheel]",
        'packages = ["src/ccwc"]',
    ]

    # (first_idx, last_idx, colour, title, subtitle) — the three conceptual tables.
    groups = [
        (0, 5, c["normal"], "[project]",
         "WHO your package is:\nname · version · deps (PEP 621)"),
        (7, 8, c["accent"], "[project.scripts]",
         "the console command it installs\n(taught in Phase 7)"),
        (10, 15, c["success"], "[build-system] + [tool.hatch]",
         "HOW to build the wheel:\nbackend + where the code lives"),
    ]

    dy = 0.60
    top = 10.0

    def yline(i: int) -> float:
        return top - i * dy

    fig, ax = plt.subplots(figsize=(9.6, 6.6))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 11)
    ax.axis("off")

    # Filename header.
    ax.text(0.42, 10.6, "challenges/01-wc/pyproject.toml", ha="left", va="center",
            fontsize=10, fontfamily="monospace", fontweight="bold", color=c["ink"])

    # Group boxes (behind the code), each with a labelled connector on the right.
    for a, b, col, title, sub in groups:
        y_top = yline(a) + 0.32
        y_bot = yline(b) - 0.30
        ax.add_patch(Rectangle((0.2, y_bot), 6.7, y_top - y_bot,
                               facecolor=col, alpha=0.14,
                               edgecolor=col, linewidth=1.4))
        ymid = (y_top + y_bot) / 2
        ax.plot([6.9, 7.25], [ymid, ymid], color=col, linewidth=1.4)
        ax.text(7.35, ymid + 0.18, title, ha="left", va="center",
                color=col, fontsize=10.5, fontweight="bold")
        ax.text(7.35, ymid - 0.28, sub, ha="left", va="center",
                color=c["ink"], fontsize=8.4)

    # The code lines on top; table headers in bold.
    for i, ln in enumerate(lines):
        ax.text(0.42, yline(i), ln, ha="left", va="center",
                fontsize=9.2, fontfamily="monospace", color=c["ink"],
                fontweight="bold" if ln.startswith("[") else "normal")

    ax.text(0.2, 0.30,
            "one declarative file: metadata + build system + entry point — no setup.py needed",
            ha="left", va="center", color=c["muted"], fontsize=8.5, style="italic")

    ctx.save_fig(fig, "fig-6-anatomy")
