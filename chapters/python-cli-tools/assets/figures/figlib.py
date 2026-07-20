"""Shared helpers for chapter figures. Deterministic, offline, Agg-only.

Every figure fragment lives in parts/fig_<phase>_<slug>.py and defines a
top-level `build(ctx)` that either:
  - draws on matplotlib and calls ctx.save_fig(fig, "fig-<phase>-<slug>")
  - or returns a graphviz DOT string via ctx.render_dot("fig-<phase>-<slug>", dot)

make_figures.py discovers and runs them all. No randomness without a seeded rng;
if you need one, use ctx.rng.
"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # headless; must precede pyplot import
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

FIG_DIR = Path(__file__).resolve().parent

# A small, colorblind-safe role palette used across the chapter's diagrams.
COLORS = {
    "normal": "#4C78A8",   # blue  — the happy path / data
    "success": "#59A14F",  # green — success / stdout
    "failure": "#E15759",  # red   — error / stderr / exit!=0
    "accent": "#F28E2B",   # orange — "the point" highlight
    "muted": "#BAB0AC",    # grey  — context / dropped detail
    "ink": "#2B2B2B",
}


class FigCtx:
    """Passed to every build(); bundles output dir, palette, rng, and helpers."""

    def __init__(self) -> None:
        self.dir = FIG_DIR
        self.colors = COLORS
        self.rng = np.random.default_rng(42)  # determinism
        self.has_dot = shutil.which("dot") is not None
        self.skipped: list[str] = []

    def save_fig(self, fig, name: str) -> None:
        out = self.dir / f"{name}.png"
        fig.savefig(out, dpi=120, bbox_inches="tight")
        plt.close(fig)
        print(f"  wrote {out.name}")

    def render_dot(self, name: str, dot: str) -> None:
        out = self.dir / f"{name}.png"
        if not self.has_dot:
            self.skipped.append(name)
            print(f"  SKIP {name} (graphviz 'dot' not on PATH)")
            return
        subprocess.run(
            ["dot", "-Tpng", "-Gdpi=120", "-o", str(out)],
            input=dot.encode("utf-8"),
            check=True,
        )
        print(f"  wrote {out.name} (dot)")


def dot_header(rankdir: str = "LR") -> str:
    """Common graphviz preamble with the chapter's node styling."""
    return f"""digraph G {{
  rankdir={rankdir};
  bgcolor="transparent";
  node [shape=box style="rounded,filled" fontname="Helvetica" fontsize=11
        color="#2B2B2B" penwidth=1.2];
  edge [fontname="Helvetica" fontsize=10 color="#2B2B2B"];
"""
