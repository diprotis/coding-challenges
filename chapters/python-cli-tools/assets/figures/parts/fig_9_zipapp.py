"""Phase 9 figure: how a directory of code becomes one runnable .pyz.

Renders fig-9-zipapp-build.png (graphviz, LR): your src/pkg/ (with a __main__.py
that zipapp generates from the `-m pkg.cli:main` spec) goes through
`python -m zipapp` and comes out as a single tool.pyz — a zip carrying a shebang
line — that runs with `./tool.pyz` on any machine that has a Python. Uses the
exact command and filename from the phase's worked example.
"""
from __future__ import annotations


def build(ctx):
    c = ctx.colors
    import figlib

    dot = figlib.dot_header("LR") + f"""
      labelloc="b";
      src  [label="src/taskcli/\\n(your package)\\n+ __main__.py" fillcolor="{c['normal']}" fontcolor=white];
      tool [label="python -m zipapp\\n-m taskcli.cli:main\\n-p '/usr/bin/env python3'" shape=note fillcolor="{c['accent']}" fontcolor=white];
      pyz  [label="taskcli.pyz\\n(one zip file,\\nwith a shebang line)" fillcolor="{c['ink']}" fontcolor=white penwidth=2];
      run  [label="./taskcli.pyz\\nruns on any machine\\nthat has Python" fillcolor="{c['success']}" fontcolor=white];

      src  -> tool [label="bundle"];
      tool -> pyz  [label="write"];
      pyz  -> run  [label="chmod +x" color="{c['success']}" fontcolor="{c['success']}" penwidth=2.2];
    }}
    """
    ctx.render_dot("fig-9-zipapp-build", dot)
