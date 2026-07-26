"""Phase 6 figure: how declarative source becomes an installable tool.

Renders fig-6-build-flow.png (graphviz, LR): pyproject.toml (metadata) + src/ccwc/
(code) -> the build backend (hatchling.build) -> a wheel (ccwc-0.1.0-py3-none-any.whl)
-> pip/uv install -> `import ccwc` works AND the `ccwc` command is on PATH. The wheel
name uses the real version (0.1.0) from challenges/01-wc/pyproject.toml.
"""
from __future__ import annotations


def build(ctx):
    c = ctx.colors
    import figlib

    dot = figlib.dot_header("LR") + f"""
      meta [label="pyproject.toml\\n(metadata + [build-system])" fillcolor="{c['normal']}" fontcolor="white"];
      src  [label="src/ccwc/\\n(your code)" fillcolor="{c['normal']}" fontcolor="white"];
      be   [label="build backend\\nhatchling.build" fillcolor="{c['accent']}" fontcolor="white" penwidth=2];
      whl  [label="ccwc-0.1.0-\\npy3-none-any.whl\\n(a wheel)" fillcolor="{c['ink']}" fontcolor="white"];
      inst [label="pip / uv install" fillcolor="{c['muted']}" fontcolor="{c['ink']}"];
      run  [label="import ccwc  ✓\\n$ ccwc         ✓" fillcolor="{c['success']}" fontcolor="white" penwidth=2];

      meta -> be [label="how to build"];
      src  -> be [label="what to pack"];
      be   -> whl [label="builds" color="{c['accent']}" fontcolor="{c['accent']}" penwidth=2];
      whl  -> inst;
      inst -> run [label="importable + on PATH" color="{c['success']}" fontcolor="{c['success']}" penwidth=2];
    }}
    """
    ctx.render_dot("fig-6-build-flow", dot)
