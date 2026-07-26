"""Phase 7 figure: what a console-script entry point resolves to at runtime.

Renders fig-7-entrypoint-resolution.png (graphviz, LR). Traces the REAL
`ccwc = "ccwc.cli:main"` from challenges/01-wc/pyproject.toml through the shim
the build backend generates in .venv/bin, into the import-then-getattr-then-call
that the shim performs. The `:` in the recipe splits into a module import (left)
and an attribute lookup (right); the call's return value becomes the exit code.
"""
from __future__ import annotations


def build(ctx):
    c = ctx.colors
    import figlib

    dot = figlib.dot_header("LR") + f"""
      typed [label="you type:\\n$ ccwc" fillcolor="{c['muted']}" fontcolor="{c['ink']}"];
      shim  [label="generated shim\\n.venv/bin/ccwc\\n———\\nfrom ccwc.cli import main\\nsys.exit(main())"
             fillcolor="{c['ink']}" fontcolor="white" penwidth=2];
      mod   [label="import_module(\\"ccwc.cli\\")\\n(left of the colon)" fillcolor="{c['normal']}" fontcolor="white"];
      attr  [label="getattr(module, \\"main\\")\\n(right of the colon)" fillcolor="{c['accent']}" fontcolor="white"];
      call  [label="sys.exit(main())\\nreturn value → exit code" fillcolor="{c['success']}" fontcolor="white" penwidth=2];

      typed -> shim [label="the recipe, set at install time:\\nccwc = \\"ccwc.cli:main\\""
                     fontcolor="{c['accent']}"];
      shim  -> mod  [label="import the module"];
      mod   -> attr [label="then walk the attribute"];
      attr  -> call [label="call it" color="{c['success']}" fontcolor="{c['success']}" penwidth=2.2];
    }}
    """
    ctx.render_dot("fig-7-entrypoint-resolution", dot)
