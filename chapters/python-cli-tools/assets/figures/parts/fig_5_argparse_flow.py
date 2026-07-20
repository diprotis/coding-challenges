"""Phase 5 figure: how argparse turns argv into a validated Namespace.

Renders fig-5-argparse-flow.png (graphviz, LR): argv -> ArgumentParser (the
declared interface) -> parse_args -> Namespace -> your logic. Two branches leave
parse_args: a usage error (red -> stderr + exit 2) and -h/--help (accent ->
help text + exit 0). The point: you DECLARE the interface, argparse enforces the
phase-4 contract for free.
"""
from __future__ import annotations


def build(ctx):
    c = ctx.colors
    import figlib

    dot = figlib.dot_header("LR") + f"""
      argv [label="argv\\n['report.log', '-n', '5']" fillcolor="{c['muted']}" fontcolor="{c['ink']}"];
      parser [label="ArgumentParser\\nadd_argument('path')\\nadd_argument('-n','--lines', type=int, default=10)" fillcolor="{c['normal']}" fontcolor="white"];
      parse [label="parse_args(argv)" fillcolor="{c['ink']}" fontcolor="white" penwidth=2];
      ns [label="Namespace(path='report.log',\\nlines=5, verbose=False)" fillcolor="{c['success']}" fontcolor="white"];
      logic [label="your logic\\nargs.path, args.lines" fillcolor="{c['muted']}" fontcolor="{c['ink']}"];

      err  [label="usage -> stderr\\nexit code 2" fillcolor="{c['failure']}" fontcolor="white"];
      help [label="help text -> stdout\\nexit code 0" fillcolor="{c['accent']}" fontcolor="white"];

      argv   -> parser [label="you declare"];
      parser -> parse;
      parse  -> ns    [label="valid" color="{c['success']}" fontcolor="{c['success']}" penwidth=2.4];
      ns     -> logic;
      parse  -> err   [label="bad flag / missing arg" color="{c['failure']}" fontcolor="{c['failure']}" penwidth=2.2];
      parse  -> help  [label="-h / --help" color="{c['accent']}" fontcolor="{c['accent']}" penwidth=2.2];
    }}
    """
    ctx.render_dot("fig-5-argparse-flow", dot)
