"""taskcli — reference solution. A task tracker: Part B's argparse subcommands
over Part A's file storage and exit-code contract.

Storage format: JSON Lines — one task object per line in the store file. Each
task is {"id": int, "text": str, "done": bool, "priority": "low|med|high"}. The
next id is max(existing ids) + 1. A missing store file means "no tasks yet".

Part C packages this module and points a console script at `taskcli:main`, so
`main(argv)` is the load-bearing entry point — keep its signature.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

PRIORITIES = ("low", "med", "high")


# --- storage (Part A muscles) ---------------------------------------------

def _load(store_path: str) -> list[dict]:
    path = Path(store_path)
    if not path.exists():
        return []
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def _save(store_path: str, tasks: list[dict]) -> None:
    Path(store_path).write_text(
        "".join(json.dumps(task) + "\n" for task in tasks), encoding="utf-8"
    )


def _next_id(tasks: list[dict]) -> int:
    return max((task["id"] for task in tasks), default=0) + 1


def _format(task: dict) -> str:
    box = "[x]" if task["done"] else "[ ]"
    return f"{box} {task['id']} ({task['priority']}) {task['text']}"


# --- CLI (Part B muscles) --------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="taskcli", description="A tiny command-line task tracker."
    )
    # Global option, BEFORE the subcommand. Default: env var, then a filename.
    parser.add_argument(
        "--store",
        default=os.environ.get("TASKCLI_STORE", "tasks.jsonl"),
        metavar="PATH",
        help="task store file (default: $TASKCLI_STORE or tasks.jsonl)",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_add = sub.add_parser("add", help="add a task")
    p_add.add_argument("text", help="the task description")
    p_add.add_argument(
        "--priority", choices=PRIORITIES, default="med",
        help="task priority (default: med)",
    )

    p_list = sub.add_parser("list", help="list tasks")
    p_list.add_argument(
        "--all", action="store_true", help="include completed tasks"
    )

    p_done = sub.add_parser("done", help="mark a task done")
    p_done.add_argument("id", type=int, help="task id")

    p_rm = sub.add_parser("rm", help="remove a task")
    p_rm.add_argument("id", type=int, help="task id")

    return parser


def _find(tasks: list[dict], task_id: int) -> int | None:
    return next((i for i, t in enumerate(tasks) if t["id"] == task_id), None)


def main(argv: list[str] | None = None) -> int:
    if argv is None:
        argv = sys.argv[1:]
    args = build_parser().parse_args(argv)
    tasks = _load(args.store)

    if args.cmd == "add":
        task = {
            "id": _next_id(tasks),
            "text": args.text,
            "done": False,
            "priority": args.priority,
        }
        tasks.append(task)
        _save(args.store, tasks)
        print(f"added #{task['id']}: {task['text']}")
        return 0

    if args.cmd == "list":
        shown = tasks if args.all else [t for t in tasks if not t["done"]]
        for task in shown:
            print(_format(task))
        return 0

    if args.cmd in ("done", "rm"):
        idx = _find(tasks, args.id)
        if idx is None:
            print(f"taskcli: no task with id {args.id}", file=sys.stderr)
            return 1
        if args.cmd == "done":
            tasks[idx]["done"] = True
        else:
            tasks.pop(idx)
        _save(args.store, tasks)
        return 0

    return 0  # unreachable: required=True guarantees a known subcommand


if __name__ == "__main__":
    raise SystemExit(main())
