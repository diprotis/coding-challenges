"""Phase 8 figure: the shape of THIS repo as a uv workspace.

Renders fig-8-workspace-structure.png (graphviz, TB): the workspace root
(pyproject.toml with [tool.uv.workspace], the single uv.lock, the single shared
.venv) sits above the globbed members challenges/01-wc (dist `ccwc`) and a
future challenges/NN-... . The one lock + one venv fan out to every member —
that is the whole point of a workspace. Real names from the repo's pyproject.
"""
from __future__ import annotations


def build(ctx):
    c = ctx.colors
    import figlib

    dot = figlib.dot_header("TB") + f"""
      // --- the workspace root: orchestrator, not a package ---
      root [label="coding-challenges/  (workspace root)\\npyproject.toml — [tool.uv.workspace]\\npackage = false" \
            fillcolor="{c['ink']}" fontcolor="white" penwidth=2];

      // --- the two shared, root-level artifacts ---
      lock [label="uv.lock\\n(one resolved lockfile — commit it)" fillcolor="{c['accent']}" fontcolor="white"];
      venv [label=".venv/\\n(one shared virtualenv)" fillcolor="{c['accent']}" fontcolor="white"];

      // --- the globbed members: each a normal installable package ---
      m1 [label="challenges/01-wc/\\npyproject.toml → dist `ccwc`\\n[project.scripts] ccwc = ccwc.cli:main" \
          fillcolor="{c['normal']}" fontcolor="white"];
      m2 [label="challenges/NN-.../\\npyproject.toml → dist `ccNN`\\n(the next challenge)" \
          fillcolor="{c['muted']}" fontcolor="{c['ink']}" style="rounded,filled,dashed"];

      root -> m1 [label="members = [\\\"challenges/*\\\"]" fontcolor="{c['ink']}"];
      root -> m2 [style=dashed color="{c['muted']}" fontcolor="{c['muted']}" label="(same glob)"];

      // the shared artifacts serve BOTH members
      lock -> m1 [style=dotted color="{c['accent']}" arrowhead=none];
      lock -> m2 [style=dotted color="{c['accent']}" arrowhead=none];
      venv -> m1 [style=dotted color="{c['accent']}" arrowhead=none label="editable install" fontcolor="{c['accent']}"];
      venv -> m2 [style=dotted color="{c['accent']}" arrowhead=none];

      {{ rank=same; lock; venv; }}
    }}
    """
    ctx.render_dot("fig-8-workspace-structure", dot)
