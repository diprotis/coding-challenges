"""Phase 5 figure: the subcommand tree — one program, several verbs.

Renders fig-5-subcommand-tree.png (graphviz, TB): the root parser `notectl`
fans out through add_subparsers into three subparsers (add / list / done), each
owning its own arguments. This is the git commit / docker run / uv add pattern:
a single entry point that dispatches on the first positional (the verb).
"""
from __future__ import annotations


def build(ctx):
    c = ctx.colors
    import figlib

    dot = figlib.dot_header("TB") + f"""
      root [label="notectl\\n(root ArgumentParser)" fillcolor="{c['ink']}" fontcolor="white" penwidth=2];
      sub  [label="add_subparsers(dest='cmd', required=True)" shape=box style="filled" fillcolor="{c['muted']}" fontcolor="{c['ink']}"];

      add  [label="add" fillcolor="{c['normal']}" fontcolor="white"];
      lst  [label="list" fillcolor="{c['normal']}" fontcolor="white"];
      done [label="done" fillcolor="{c['normal']}" fontcolor="white"];

      add_a  [label="TEXT  (positional)" fillcolor="{c['success']}" fontcolor="white"];
      lst_a  [label="--all  (store_true)" fillcolor="{c['success']}" fontcolor="white"];
      done_a [label="N  (type=int)" fillcolor="{c['success']}" fontcolor="white"];

      root -> sub;
      sub -> add; sub -> lst; sub -> done;
      add -> add_a; lst -> lst_a; done -> done_a;
    }}
    """
    ctx.render_dot("fig-5-subcommand-tree", dot)
