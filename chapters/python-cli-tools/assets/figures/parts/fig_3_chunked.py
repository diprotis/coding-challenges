"""fig-3-chunked-read — the sliding fixed-size window over a big file.

A multi-gigabyte file feeds a loop that only ever holds ONE 64 KiB chunk at a
time; each chunk is written out and then overwritten by the next. The live
buffer (highlighted) is constant no matter how big the file is. Mirrors
`while chunk := f.read(65536):` from the phase and the c3-chunkcopy challenge.
"""
from __future__ import annotations

import figlib


def build(ctx):
    c = ctx.colors
    d = figlib.dot_header("LR") + f"""
      labelloc="t";
      fontname="Helvetica"; fontsize=12;
      label="Copying a 10 GB file with a 64 KiB window: only one chunk is ever live";

      bigfile [label="src: 10 GB file\\non disk" shape=cylinder
               fillcolor="{c['normal']}" fontcolor=white width=1.4];

      subgraph cluster_buf {{
        label="live buffer (constant 64 KiB)"; fontsize=10; color="{c['accent']}";
        style="rounded,dashed"; penwidth=2;
        chunk [label="chunk = f.read(65536)\\n64 KiB" fillcolor="{c['accent']}" fontcolor=white];
      }}

      out [label="dst: 10 GB file\\non disk" shape=cylinder
           fillcolor="{c['success']}" fontcolor=white width=1.4];

      bigfile -> chunk [label="read next\\n64 KiB"];
      chunk -> out [label="write it out"];
      chunk -> chunk [label="loop: overwrite\\nwith next chunk" color="{c['accent']}"];
    }}"""
    ctx.render_dot("fig-3-chunked-read", d)
