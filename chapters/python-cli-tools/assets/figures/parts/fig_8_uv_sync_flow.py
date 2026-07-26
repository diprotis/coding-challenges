"""Phase 8 figure: what `uv sync` builds and what `uv run` uses.

Renders fig-8-uv-sync-flow.png (graphviz, LR): the inputs (root + member
pyproject.toml files, plus uv.lock) feed `uv sync`, which materialises the one
shared .venv with every member installed EDITABLE. Then `uv run ccwc` and
`uv run pytest` execute inside that venv without you ever activating it. Sync
builds the env once; run just uses it.
"""
from __future__ import annotations


def build(ctx):
    c = ctx.colors
    import figlib

    dot = figlib.dot_header("LR") + f"""
      // inputs
      inputs [label="pyproject.toml (root + members)\\n+  uv.lock" \
              fillcolor="{c['muted']}" fontcolor="{c['ink']}"];

      // the two commands (the point) in accent
      sync [label="uv sync" fillcolor="{c['accent']}" fontcolor="white" penwidth=2 shape=box];

      // the built environment
      venv [label=".venv/  (shared)\\nccwc installed EDITABLE\\n→ points at challenges/01-wc/src" \
            fillcolor="{c['normal']}" fontcolor="white"];

      // the run commands
      run1 [label="uv run ccwc ..." fillcolor="{c['success']}" fontcolor="white"];
      run2 [label="uv run pytest" fillcolor="{c['success']}" fontcolor="white"];

      inputs -> sync [label="resolve + install"];
      sync   -> venv [label="materialise env once" penwidth=2 color="{c['accent']}" fontcolor="{c['accent']}"];
      venv   -> run1 [label="no activation needed" color="{c['success']}" fontcolor="{c['success']}"];
      venv   -> run2 [color="{c['success']}"];
    }}
    """
    ctx.render_dot("fig-8-uv-sync-flow", dot)
