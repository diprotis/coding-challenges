"""fig-2-encoding-widths: how many bytes does "héllo wörld" take?

Same 11-character string, four encodings. Exact byte counts (computed on
CPython 3.12, verify with `"héllo wörld".encode(enc)`):

    ascii    : raises UnicodeEncodeError (é, ö are not ASCII)
    latin-1  : 11 bytes  (every char fits in one byte here)
    utf-8    : 13 bytes  (9 ASCII chars x1  +  2 non-ASCII x2)
    utf-16   : 24 bytes  (11 chars x2  +  2-byte BOM)

The chart stacks the composition so the "variable width" of UTF-8 and the
"2 bytes/char + BOM" shape of UTF-16 are visible, not just asserted.
"""
from __future__ import annotations


def build(ctx):
    import matplotlib.pyplot as plt

    c = ctx.colors
    fig, ax = plt.subplots(figsize=(6.2, 3.6))

    labels = ["ascii", "latin-1", "utf-8", "utf-16"]
    x = range(len(labels))

    # latin-1: single flat segment (1 byte/char).
    ax.bar(1, 11, color=c["muted"], edgecolor=c["ink"], linewidth=0.8)

    # utf-8: 9 ASCII bytes (x1) + 4 bytes for the 2 non-ASCII chars (x2) = 13.
    ax.bar(2, 9, color=c["accent"], edgecolor=c["ink"], linewidth=0.8)
    ax.bar(2, 4, bottom=9, color=c["accent"], edgecolor=c["ink"],
           linewidth=0.8, hatch="////", alpha=0.65)

    # utf-16: 11 chars x2 = 22, plus a 2-byte BOM on top = 24.
    ax.bar(3, 22, color=c["normal"], edgecolor=c["ink"], linewidth=0.8)
    ax.bar(3, 2, bottom=22, color=c["muted"], edgecolor=c["ink"], linewidth=0.8)

    # ascii: it cannot encode this string at all. Draw a hatched red stub so the
    # column is visibly "broken", and annotate the real reason.
    ax.bar(0, 1.2, color="none", edgecolor=c["failure"], linewidth=1.6,
           hatch="xxx")
    ax.annotate("✗ raises\nUnicodeEncodeError", xy=(0, 1.6),
                ha="center", va="bottom", fontsize=8.5, color=c["failure"])

    # Total byte labels on top of each working bar.
    for xi, total in ((1, 11), (2, 13), (3, 24)):
        ax.annotate(f"{total} B", xy=(xi, total), xytext=(0, 3),
                    textcoords="offset points", ha="center",
                    fontsize=10, fontweight="bold", color=c["ink"])

    # Segment callouts.
    ax.annotate("BOM", xy=(3, 23), ha="center", va="center", fontsize=7.5,
                color=c["ink"])
    ax.annotate("2 non-ASCII\nchars x2", xy=(2, 11), ha="center", va="center",
                fontsize=7.5, color=c["ink"])

    ax.set_xticks(list(x))
    ax.set_xticklabels(labels)
    ax.set_ylabel("bytes on disk")
    ax.set_ylim(0, 27)
    ax.set_title('"héllo wörld"  —  11 characters, wildly different byte counts',
                 fontsize=11)
    ax.spines[["top", "right"]].set_visible(False)

    ctx.save_fig(fig, "fig-2-encoding-widths")
