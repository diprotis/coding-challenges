"""Phase 4, figure 2: the CLI contract as a decision flow.

Graphviz. Input source (file arg? else stdin) -> process -> one of three exits:
success (stdout, exit 0, green), usage error (stderr + usage, exit 2, red),
runtime error (stderr, exit 1, red). Error edges are dashed red. This is the
"grammar" every well-behaved Unix filter honours; argparse (phase 5) automates
the usage-error branch.
"""
from __future__ import annotations

from string import Template

import figlib


def build(ctx):
    c = ctx.colors
    body = Template(
        '''
  argv  [label="sys.argv[1:]" shape=note fillcolor="$muted" fontcolor="$ink"];

  usable [label="args usable?\\n(known flags,\\nrequired args present)"
          shape=diamond fillcolor="$accent" fontcolor="$ink"];
  src   [label="pick input:\\nfile arg? open it\\nelse read stdin"
         fillcolor="$normal" fontcolor="white"];
  proc  [label="process the input" fillcolor="$normal" fontcolor="white"];
  ran   [label="ran cleanly?" shape=diamond fillcolor="$accent" fontcolor="$ink"];

  ok    [label="result -> stdout\\nexit 0" fillcolor="$success" fontcolor="white"];
  usage [label="error + usage -> stderr\\nexit 2  (usage error)"
         fillcolor="$failure" fontcolor="white"];
  rerr  [label="error -> stderr\\nexit 1  (runtime error)"
         fillcolor="$failure" fontcolor="white"];

  argv  -> usable;
  usable -> src   [label="yes"];
  usable -> usage [label="bad flag / missing arg" style=dashed color="$failure"
                   fontcolor="$failure"];
  src   -> proc;
  proc  -> ran;
  ran   -> ok    [label="yes"];
  ran   -> rerr  [label="file not found / I/O error" style=dashed color="$failure"
                  fontcolor="$failure"];
}'''
    ).substitute(**c)
    d = figlib.dot_header("TB") + body
    ctx.render_dot("fig-4-cli-contract", d)
