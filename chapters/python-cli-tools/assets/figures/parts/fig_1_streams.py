"""Phase 1 figure: the three-streams model of a Unix program.

Renders fig-1-streams-model.png (graphviz, LR): stdin flows into "your program",
stdout leaves as the answer (green, → a pipe or file), stderr leaves as the
commentary (red, → the terminal, surviving 2>/dev/null and the pipe).
"""
from __future__ import annotations


def build(ctx):
    c = ctx.colors
    import figlib

    dot = figlib.dot_header("LR") + f"""
      in   [label="keyboard  ·  file  ·  | pipe" fillcolor="{c['muted']}" fontcolor="{c['ink']}"];
      proc [label="your program" fillcolor="{c['ink']}" fontcolor="white" penwidth=2];
      out  [label="| next   or   > out.txt" fillcolor="{c['success']}" fontcolor="white"];
      err  [label="your terminal\\n(survives 2>/dev/null,\\nsurvives the | pipe)" fillcolor="{c['failure']}" fontcolor="white"];

      in   -> proc [label="stdin — the work"];
      proc -> out  [label="stdout — the answer" color="{c['success']}" fontcolor="{c['success']}" penwidth=2.4];
      proc -> err  [label="stderr — the commentary" color="{c['failure']}" fontcolor="{c['failure']}" penwidth=2.4];
    }}
    """
    ctx.render_dot("fig-1-streams-model", dot)
