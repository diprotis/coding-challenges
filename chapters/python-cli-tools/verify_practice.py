#!/usr/bin/env python3
"""Verify the practice ladder's integrity.

For every practice item dir (one that contains a test_*.py judge), run the judge
TWICE in an isolated temp copy:

  1. against the SHIPPED stub  -> must FAIL   (a stub that passes = broken judge)
  2. against solution/<slug>.py -> must PASS  (a solution that fails = broken solution)

Prints a per-item PASS/FAIL matrix and exits non-zero if any item violates the
contract. Deterministic, offline. Run with a pytest-capable interpreter:

    uv run python chapters/python-cli-tools/verify_practice.py
    # or
    .venv/bin/python chapters/python-cli-tools/verify_practice.py
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PRACTICE = Path(__file__).resolve().parent / "practice"


def find_items(root: Path) -> list[Path]:
    items = []
    for test in sorted(root.rglob("test_*.py")):
        # skip anything inside a solution/ dir
        if "solution" in test.relative_to(root).parts:
            continue
        items.append(test.parent)
    # dedupe (a dir with multiple test files counts once) preserving order
    seen, out = set(), []
    for d in items:
        if d not in seen:
            seen.add(d)
            out.append(d)
    return out


def judge_module(item: Path) -> Path | None:
    tests = list(item.glob("test_*.py"))
    return tests[0] if tests else None


def slug_of(item: Path, test: Path) -> str:
    # test_shout.py -> shout
    return test.name[len("test_"):-len(".py")]


def run_judge(workdir: Path, test_name: str) -> tuple[bool, str]:
    """Return (passed, output). Runs pytest on the single judge file in workdir."""
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", test_name, "-q", "--no-header", "-p", "no:cacheprovider"],
        cwd=workdir,
        capture_output=True,
        text=True,
    )
    return proc.returncode == 0, proc.stdout + proc.stderr


def verify_item(item: Path) -> dict:
    test = judge_module(item)
    result = {"item": item.name, "ok": False, "detail": ""}
    if test is None:
        result["detail"] = "NO test_*.py judge found"
        return result
    slug = slug_of(item, test)
    stub = item / f"{slug}.py"
    sol = item / "solution" / f"{slug}.py"
    if not stub.exists():
        result["detail"] = f"missing stub {slug}.py"
        return result
    if not sol.exists():
        result["detail"] = f"missing solution/{slug}.py"
        return result

    with tempfile.TemporaryDirectory() as td:
        work = Path(td) / item.name
        shutil.copytree(item, work)
        # 1. stub must FAIL
        stub_pass, stub_out = run_judge(work, test.name)
        # 2. solution must PASS
        shutil.copyfile(work / "solution" / f"{slug}.py", work / f"{slug}.py")
        sol_pass, sol_out = run_judge(work, test.name)

    stub_ok = not stub_pass  # we WANT the stub to fail
    result["stub_fails"] = stub_ok
    result["solution_passes"] = sol_pass
    result["ok"] = stub_ok and sol_pass
    if not stub_ok:
        result["detail"] = "STUB PASSES (judge too weak!):\n" + tail(stub_out)
    elif not sol_pass:
        result["detail"] = "SOLUTION FAILS judge:\n" + tail(sol_out)
    else:
        result["detail"] = "stub fails ✔  solution passes ✔"
    return result


def tail(s: str, n: int = 25) -> str:
    lines = s.strip().splitlines()
    return "\n".join(lines[-n:])


def main() -> int:
    items = find_items(PRACTICE)
    if not items:
        print("no practice items found (agents may still be running)")
        return 1
    print(f"verifying {len(items)} practice items under {PRACTICE}\n")
    results = [verify_item(it) for it in items]
    width = max(len(r["item"]) for r in results)
    bad = []
    for r in results:
        mark = "PASS" if r["ok"] else "FAIL"
        stub = "stub✗" if r.get("stub_fails") else "stub✓!"
        sol = "sol✓" if r.get("solution_passes") else "sol✗!"
        print(f"[{mark}] {r['item']:<{width}}  {stub:<6} {sol:<5}")
        if not r["ok"]:
            bad.append(r)
    print(f"\n{len(results) - len(bad)}/{len(results)} items OK")
    if bad:
        print("\n===== VIOLATIONS =====")
        for r in bad:
            print(f"\n--- {r['item']} ---\n{r['detail']}")
        return 1
    print("ALL PRACTICE ITEMS PASS THE CONTRACT (stub fails, solution passes).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
