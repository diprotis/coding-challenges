"""shipit — a release helper that builds the right artifact for an audience.

Reference solution.
"""
from __future__ import annotations

import os
import zipapp


def shipit(source_dir: str, entry: str, audience: str, out_dir: str) -> dict:
    """Produce a distribution artifact for AUDIENCE; return a dict describing it.

    - audience="pyz":    build a zipapp at out_dir/<pkg>.pyz.
    - audience="module": ensure source has a __main__.py; report the run command.
    - anything else:     raise ValueError.
    """
    pkg = os.path.basename(os.path.normpath(source_dir))
    os.makedirs(out_dir, exist_ok=True)

    if audience == "pyz":
        target = os.path.join(out_dir, f"{pkg}.pyz")
        # entry is "module:function" relative to the archive root; zipapp writes
        # the __main__.py that imports and calls it.
        zipapp.create_archive(source_dir, target=target, main=entry)
        return {"kind": "zipapp", "path": target}

    if audience == "module":
        main_py = os.path.join(source_dir, "__main__.py")
        if not os.path.exists(main_py):
            module, func = entry.split(":")
            # Relative import so `python -m <pkg>` resolves it inside the package.
            content = f"from .{module} import {func}\nraise SystemExit({func}())\n"
            with open(main_py, "w", encoding="utf-8") as f:
                f.write(content)
        return {"kind": "module", "runcmd": f"python -m {pkg}"}

    raise ValueError(f"unknown audience: {audience!r}")
