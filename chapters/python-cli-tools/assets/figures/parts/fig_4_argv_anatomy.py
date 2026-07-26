"""Phase 4, figure 1: anatomy of `sys.argv` for the command `mytool -n 5 data.txt`.

Graphviz. Shows the shell splitting one command line into the list of strings your
program receives, with argv[0] (the program name) called out separately from
argv[1:] (the strings you must interpret). Uses the exact tokens from the phase's
worked example so the figure and prose stay in sync.
"""
from __future__ import annotations

from string import Template

import figlib


def build(ctx):
    c = ctx.colors
    # string.Template ($name) so literal graphviz braces need no escaping.
    body = Template(
        '''
  labelloc="t";

  shell [label="you type:   mytool -n 5 data.txt" shape=note
         fillcolor="$muted" fontcolor="$ink"];

  subgraph cluster_argv {
    label="sys.argv  —  a list of str handed to your program";
    fontname="Helvetica"; fontsize=11; color="$ink"; style="rounded";
    a0 [label="[0]\\n'mytool'"   fillcolor="$accent" fontcolor="$ink"];
    a1 [label="[1]\\n'-n'"       fillcolor="$normal" fontcolor="white"];
    a2 [label="[2]\\n'5'"        fillcolor="$normal" fontcolor="white"];
    a3 [label="[3]\\n'data.txt'" fillcolor="$normal" fontcolor="white"];
    a0 -> a1 -> a2 -> a3 [style=invis];
    {rank=same; a0; a1; a2; a3;}
  }

  note0 [label="argv[0]  =  the program name" shape=plaintext fontcolor="$accent"];
  note1 [label="argv[1:]  =  three strings YOU must interpret" shape=plaintext
         fontcolor="$normal"];

  shell -> a0 [label="  the SHELL splits on whitespace,\\n  expands globs, strips quotes"
               fontcolor="$ink"];
  a0 -> note0 [style=dotted arrowhead=none color="$accent"];
  a2 -> note1 [style=dotted arrowhead=none color="$normal"];
}'''
    ).substitute(**c)
    d = figlib.dot_header("TB") + body
    ctx.render_dot("fig-4-argv-anatomy", d)
