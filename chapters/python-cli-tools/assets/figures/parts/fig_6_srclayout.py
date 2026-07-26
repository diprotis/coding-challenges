"""Phase 6 figure: the real ccwc project tree under a src layout.

Renders fig-6-src-layout.png (graphviz, TB): challenges/01-wc/ -> pyproject.toml,
src/ccwc/{__init__.py, cli.py}, and tests/. The annotation drives the point home:
the code lives under src/, so it is NOT importable until the package is installed.
Uses the real repo paths from challenges/01-wc/.
"""
from __future__ import annotations


def build(ctx):
    c = ctx.colors
    import figlib

    dot = figlib.dot_header("TB") + f"""
      root  [label="challenges/01-wc/" fillcolor="{c['ink']}" fontcolor="white" penwidth=2];
      pp    [label="pyproject.toml\\n(metadata + build config)" fillcolor="{c['normal']}" fontcolor="white"];
      src   [label="src/" fillcolor="{c['accent']}" fontcolor="white" penwidth=2];
      pkg   [label="ccwc/\\n(the import package)" fillcolor="{c['accent']}" fontcolor="white"];
      init  [label="__init__.py\\n(marks it a package)" fillcolor="{c['muted']}" fontcolor="{c['ink']}"];
      cli   [label="cli.py\\ndef main()" fillcolor="{c['muted']}" fontcolor="{c['ink']}"];
      tests [label="tests/" fillcolor="{c['normal']}" fontcolor="white"];
      tf    [label="test_fixture.py" fillcolor="{c['muted']}" fontcolor="{c['ink']}"];
      note  [label="code lives here → you must INSTALL\\nthe package before `import ccwc` works" shape=note fillcolor="#FFF3E0" fontcolor="{c['ink']}" fontsize=9];

      root -> pp;
      root -> src;
      root -> tests;
      src  -> pkg;
      pkg  -> init;
      pkg  -> cli;
      tests -> tf;
      src  -> note [style=dashed color="{c['accent']}" arrowhead=none];
      {{ rank=same; src; note; }}
    }}
    """
    ctx.render_dot("fig-6-src-layout", dot)
