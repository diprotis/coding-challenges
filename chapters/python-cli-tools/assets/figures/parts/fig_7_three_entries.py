"""Phase 7 figure: three ways to run the same code, all converging on main().

Renders fig-7-three-entries.png (graphviz). The three doors into ccwc — the
installed console script `ccwc`, `python -m ccwc` (which runs __main__.py), and
`python src/ccwc/cli.py` (a raw file path) — all end at the same `main()`. Each
edge is annotated with what that route REQUIRES, so the reader can see what each
door buys and what it costs.
"""
from __future__ import annotations


def build(ctx):
    c = ctx.colors
    import figlib

    dot = figlib.dot_header("LR") + f"""
      script [label="$ ccwc\\nconsole script" fillcolor="{c['success']}" fontcolor="white"];
      dashm  [label="$ python -m ccwc\\nrun package by import path" fillcolor="{c['normal']}" fontcolor="white"];
      file   [label="$ python src/ccwc/cli.py\\nrun a raw file path" fillcolor="{c['accent']}" fontcolor="white"];

      dunder [label="ccwc/__main__.py\\nfrom .cli import main\\nraise SystemExit(main())"
              fillcolor="{c['muted']}" fontcolor="{c['ink']}"];
      main   [label="ccwc.cli:main()\\nthe one function" fillcolor="{c['ink']}" fontcolor="white" penwidth=2];

      script -> main   [label="needs: installed (on PATH).\\nfree once you 'uv sync'" color="{c['success']}" fontcolor="{c['success']}"];
      dashm  -> dunder [label="needs: importable on sys.path.\\nno install, no PATH entry" color="{c['normal']}" fontcolor="{c['normal']}"];
      dunder -> main;
      file   -> main   [label="needs: the file's PATH + right cwd.\\nrisks shadowing stdlib" color="{c['accent']}" fontcolor="{c['accent']}"];
    }}
    """
    ctx.render_dot("fig-7-three-entries", dot)
