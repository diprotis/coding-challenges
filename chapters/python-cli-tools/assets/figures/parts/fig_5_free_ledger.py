"""Phase 5 figure: the responsibility ledger — who writes the CLI plumbing?

Renders fig-5-free-ledger.png (matplotlib): for a small 3-flag tool, the six
jobs a CLI must do (tokenise argv, convert types, apply defaults, validate
choices, print usage on error, print --help). In phase 4 you hand-wrote all of
them; with argparse you DECLARE them and argparse does the work. Bar widths are
illustrative lines-of-code you'd type by hand vs. with argparse — the shape is
the lesson, not the exact numbers.
"""
from __future__ import annotations


def build(ctx):
    c = ctx.colors
    import matplotlib.pyplot as plt

    jobs = [
        "Print --help / -h",
        "Usage error -> stderr + exit 2",
        "Validate choices / required",
        "Apply defaults",
        "Convert types (int, path, ...)",
        "Tokenise argv (-n5, --lines=5)",
    ]
    # Illustrative LOC: what you write by hand (phase 4) vs. what you declare
    # with argparse. Declaring is a single add_argument keyword in each case.
    by_hand = [14, 8, 9, 5, 7, 16]
    with_argparse = [0, 0, 1, 1, 1, 1]

    y = range(len(jobs))
    fig, ax = plt.subplots(figsize=(7.4, 3.8))
    ax.barh([i + 0.20 for i in y], by_hand, height=0.38,
            color=c["failure"], label="phase 4: you hand-write it")
    ax.barh([i - 0.20 for i in y], with_argparse, height=0.38,
            color=c["success"], label="phase 5: you declare it (argparse does it)")

    for i, v in zip(y, by_hand):
        ax.text(v + 0.3, i + 0.20, f"~{v} LOC", va="center", fontsize=8,
                color=c["failure"])
    for i, v in zip(y, with_argparse):
        label = "free" if v == 0 else f"{v} kwarg"
        ax.text(v + 0.3, i - 0.20, label, va="center", fontsize=8,
                color=c["success"])

    ax.set_yticks(list(y))
    ax.set_yticklabels(jobs, fontsize=9)
    ax.set_xlabel("lines of code you type (illustrative)")
    ax.set_xlim(0, 19)
    ax.set_title("You declare the interface; argparse parses and validates it",
                 fontsize=11)
    ax.legend(loc="center right", bbox_to_anchor=(1.0, 0.60), fontsize=8,
              frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    ctx.save_fig(fig, "fig-5-free-ledger")
