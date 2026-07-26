#!/usr/bin/env python3
"""Regenerate ALL chapter figures. Deterministic, offline.

Usage:
    python3 assets/figures/make_figures.py         # from the chapter dir
    uv run --with matplotlib --with numpy python3 assets/figures/make_figures.py

Discovers every parts/fig_*.py module, imports it, and calls its build(ctx).
matplotlib figures need only matplotlib+numpy; graphviz figures need the system
`dot` binary (they self-skip with a message if it is missing).
"""
from __future__ import annotations

import importlib
import pkgutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import figlib  # noqa: E402
import parts  # noqa: E402


def main() -> int:
    ctx = figlib.FigCtx()
    modules = sorted(m.name for m in pkgutil.iter_modules(parts.__path__))
    fig_mods = [m for m in modules if m.startswith("fig_")]
    if not fig_mods:
        print("no parts/fig_*.py modules found", file=sys.stderr)
        return 1
    print(f"building {len(fig_mods)} figure module(s) into {HERE}")
    for name in fig_mods:
        mod = importlib.import_module(f"parts.{name}")
        if not hasattr(mod, "build"):
            print(f"  WARN parts/{name}.py has no build(ctx); skipping")
            continue
        print(f"- parts/{name}.py")
        mod.build(ctx)
    if ctx.skipped:
        print(f"\nNOTE: {len(ctx.skipped)} graphviz figure(s) skipped "
              f"(install graphviz `dot`): {', '.join(ctx.skipped)}")
    print("done.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
