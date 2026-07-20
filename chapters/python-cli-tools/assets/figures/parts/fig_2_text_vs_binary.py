"""fig-2-text-vs-binary: one file, two readings.

The same 5 bytes on disk (63 61 66 c3 a9) become the 4-char str "café" in text
mode (Python decodes UTF-8) but stay 5 raw bytes in binary mode. This is the
picture behind "byte width != char count for non-ASCII".
"""
from __future__ import annotations

import figlib


def build(ctx):
    c = ctx.colors
    d = figlib.dot_header("LR") + f"""
      disk [label="file on disk\\n63 61 66 c3 a9\\n(5 bytes)"
            fillcolor="{c['muted']}" fontcolor="{c['ink']}"];

      topen [label="open(p)\\ntext mode\\ndecode UTF-8"
             fillcolor="{c['success']}" fontcolor=white];
      bopen [label="open(p, 'rb')\\nbinary mode\\nno decode"
             fillcolor="{c['normal']}" fontcolor=white];

      s [label="'café'\\nstr — 4 chars"
         fillcolor="{c['accent']}" fontcolor="{c['ink']}"];
      b [label="raw bytes\\n63 61 66 c3 a9\\nbytes — 5 bytes"
         fillcolor="{c['normal']}" fontcolor=white];

      disk -> topen [label="text"];
      topen -> s;
      disk -> bopen [label="binary"];
      bopen -> b;
    }}"""
    ctx.render_dot("fig-2-text-vs-binary", d)
