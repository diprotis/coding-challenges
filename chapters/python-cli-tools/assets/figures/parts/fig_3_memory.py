"""fig-3-memory-vs-size — the headline figure for Phase 3.

Peak RAM vs file size, log-log. `.read()` climbs the diagonal (peak RAM = file
size, O(file)); `for line in f` stays flat near the floor (peak RAM ~ one line,
O(1)). The 8 GB RAM ceiling and the 10 GB worked-example point show WHY slurping
a big file OOM-kills the process while iteration never does.

Numbers are the exact ones used in the phase's worked example: a 10 GB log, an
8 GB laptop, a ~100 KB line+buffer working set for iteration.
"""
from __future__ import annotations


def build(ctx):
    import numpy as np
    import matplotlib.pyplot as plt

    c = ctx.colors

    # file sizes: 1 MB (0.001 GB) -> 10 GB, log-spaced
    sizes_gb = np.logspace(np.log10(0.001), np.log10(10.0), 120)
    read_ram = sizes_gb                          # .read(): peak RAM = whole file
    iter_ram = np.full_like(sizes_gb, 1e-4)      # iterate: ~one line + buffer ~100 KB

    ram_ceiling = 8.0   # typical laptop RAM (GB)

    fig, ax = plt.subplots(figsize=(6.6, 3.8))
    ax.set_xscale("log")
    ax.set_yscale("log")

    # OOM zone: anything above the RAM ceiling
    ax.axhspan(ram_ceiling, 1e2, color=c["failure"], alpha=0.08, zorder=0)
    ax.axhline(ram_ceiling, color=c["failure"], ls="--", lw=1.3, zorder=2)
    ax.text(0.0012, ram_ceiling * 1.25, "8 GB RAM ceiling — above this the OS swaps, then OOM-kills you",
            color=c["failure"], fontsize=8.5, va="bottom")

    # the two curves
    ax.plot(sizes_gb, read_ram, color=c["failure"], lw=2.6, zorder=4,
            label=r"$f.read()$  —  O(file): peak RAM = file size")
    ax.plot(sizes_gb, iter_ram, color=c["success"], lw=2.6, zorder=4,
            label=r"for line in $f$  —  O(1): peak RAM $\approx$ one line")

    # crossover: .read() meets the ceiling at 8 GB
    ax.plot([ram_ceiling], [ram_ceiling], "o", color=c["failure"], ms=6, zorder=5)
    ax.annotate("crosses the ceiling\nat an 8 GB file",
                xy=(ram_ceiling, ram_ceiling), xytext=(1.15, 22),
                color=c["failure"], fontsize=8, ha="center",
                arrowprops=dict(arrowstyle="->", color=c["failure"], lw=1.0))

    # worked-example point: the 10 GB log
    ax.plot([10.0], [10.0], "o", color=c["failure"], ms=8, zorder=6)
    ax.annotate("10 GB log:\n.read() needs ~10 GB\n-> OOM-killed",
                xy=(10.0, 10.0), xytext=(2.4, 0.9),
                color=c["ink"], fontsize=8, ha="center",
                arrowprops=dict(arrowstyle="->", color=c["ink"], lw=1.0))

    # flat-line callout
    ax.plot([10.0], [1e-4], "o", color=c["success"], ms=8, zorder=6)
    ax.annotate("10 GB log:\niterate holds ~one line\n(~100 KB), whatever the size",
                xy=(10.0, 1e-4), xytext=(0.9, 8e-4),
                color=c["ink"], fontsize=8, ha="center",
                arrowprops=dict(arrowstyle="->", color=c["ink"], lw=1.0))

    ax.set_xlim(0.001, 20)
    ax.set_ylim(1e-5, 1e2)
    ax.set_xlabel("file size  (GB, log scale)")
    ax.set_ylabel("peak RAM  (GB, log scale)")
    ax.set_title("Reading a file: what it costs in memory", fontsize=11, color=c["ink"])
    ax.grid(True, which="major", ls=":", lw=0.6, color=c["muted"], alpha=0.7)
    ax.legend(loc="lower right", fontsize=8.5, framealpha=0.95)

    ctx.save_fig(fig, "fig-3-memory-vs-size")
