"""taskcli — a command-line task tracker (Part B project).

Reader: implement `build_parser` and `main` so test_taskcli.py passes. See
README.md for the full spec, the four milestones, and the storage format.

`main(argv)` is the real entry point — Part C points a console script at
`taskcli:main`, so keep that signature intact.
"""
from __future__ import annotations

import argparse
import dataclasses
import enum
import json
import os
import sys


class Priority(enum.Enum):
    LOW = "low"
    MEDIUM = "med"
    HIGH = "high"


@dataclasses.dataclass(frozen=True)
class Task:
    id: int
    text: str
    priority: Priority
    done: bool = False

    def __str__(self) -> str:
        box = "[x]" if self.done else "[ ]"
        return f"{box} {self.id} ({self.priority.value}) {self.text}"


def _load(store) -> list[Task]:
    try:
        with open(store, "r") as f:
            lines = f.read().splitlines()
            return [Task(id=item["id"], text=item["text"], priority=Priority(item["priority"]), done=item.get("done", False)) for item in (json.loads(line) for line in lines)]
    except FileNotFoundError:
        return []


def _save(tasks: list[Task], store: str) -> None:
    with open(store, "w") as f:
        for task in tasks:
            f.write(json.dumps({"id": task.id, "text": task.text, "priority": task.priority.value, "done": task.done}) + "\n")


def priority_type(value: str) -> Priority:
    """Return the Priority enum value, or raise an argparse.ArgumentTypeError
    if the value is not a valid priority."""
    try:
        return Priority(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{value} is not a valid priority: {list(Priority.__members__.keys())}")


def build_parser() -> argparse.ArgumentParser:
    """Return the fully-wired parser: global --store + add/list/done/rm."""
    parser = argparse.ArgumentParser(prog="taskcli", description="taskcli")
    parser.add_argument("--store", default=os.environ.get("TASKCLI_STORE", "tasks.jsonl"), help="path to the task storage file")
    sub_parsers = parser.add_subparsers(dest="command", required=True)

    add_parser = sub_parsers.add_parser("add")
    add_parser.add_argument("text", help="text to add")
    add_parser.add_argument("--priority", type=priority_type, default=Priority.MEDIUM, help="priority of the task")

    list_parser = sub_parsers.add_parser("list")
    list_parser.add_argument("--all", action="store_true", help="list all tasks")

    done_parser = sub_parsers.add_parser("done")
    done_parser.add_argument("id", type=int, help="id of the task")

    rm_parser = sub_parsers.add_parser("rm")
    rm_parser.add_argument("id", type=int, help="id of the task")

    return parser


def main(argv: list[str] | None = None) -> int:
    """Entry point. argv defaults to sys.argv[1:]. Return an exit code:
    0 success, 2 usage error (via argparse), 1 runtime error. See README.md."""
    parser = build_parser()
    args = parser.parse_args(argv)

    store = args.store
    tasks: list[Task] = _load(store)  # Pass the store path to the _load function

    # Implement the logic for each command here
    if args.command == "add":
        id = len(tasks) + 1
        task = Task(id=id, text=args.text, priority=args.priority)
        tasks.append(task)
        _save(tasks, store)
        print(f"added #{task.id}: {task.text}")
    elif args.command == "list":
        for task in tasks:
            if args.all or not task.done:
                print(task)
    elif args.command == "done":
        # Logic to mark a task as done
        for task in tasks:
            if task.id == args.id:
                tasks[tasks.index(task)] = dataclasses.replace(task, done=True)
                _save(tasks, store)
                return 0
        print(f"Task with id {args.id} not found", file=sys.stderr)
        return 1
    elif args.command == "rm":
        # Logic to remove a task
        updated_tasks = []
        found = False
        updated_tasks = [task for task in tasks if task.id != args.id]
        found = len(updated_tasks) != len(tasks)
        tasks = updated_tasks
        _save(tasks, store)
        if not found:
            print(f"Task with id {args.id} not found", file=sys.stderr)
            return 1

    return 0  # Return appropriate exit code based on the operation


if __name__ == "__main__":
    raise SystemExit(main())
