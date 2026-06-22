"""Command-line interface for taskman."""

from __future__ import annotations

import argparse
import sys

from .service import TaskService, TaskNotFound
from .storage import Store

_PRIORITY_CHOICES = ("low", "medium", "high")


def _format_task(task) -> str:
    mark = "x" if task.done else " "
    parts = [f"[{mark}] {task.id}: {task.title}", f"  priority={task.priority}"]
    if task.due_date:
        parts.append(f"  due={task.due_date}")
    return "".join(parts)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="taskman", description="A small task manager.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="add a new task")
    p_add.add_argument("title", help="task title")

    sub.add_parser("list", help="list all tasks")

    p_done = sub.add_parser("done", help="mark a task complete")
    p_done.add_argument("id", type=int, help="task id")

    p_rm = sub.add_parser("rm", help="remove a task")
    p_rm.add_argument("id", type=int, help="task id")

    # update — UPD-4 not enforced: --due and --clear-due are independent flags,
    # not a mutually exclusive group.
    p_up = sub.add_parser("update", help="edit an existing task")
    p_up.add_argument("id", type=int, help="task id")
    p_up.add_argument("-t", "--title", default=None, help="new title")
    p_up.add_argument(
        "-p", "--priority",
        choices=_PRIORITY_CHOICES,
        default=None,
        help="new priority",
    )
    p_up.add_argument("-d", "--due", metavar="DATE", default=None, help="new due date (YYYY-MM-DD)")
    p_up.add_argument("--clear-due", action="store_true", help="remove the due date")

    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    service = TaskService(Store())

    try:
        if args.command == "add":
            task = service.add(args.title)
            print(f"Added {_format_task(task)}")
        elif args.command == "list":
            tasks = service.list_tasks()
            if not tasks:
                print("No tasks yet.")
            for task in tasks:
                print(_format_task(task))
        elif args.command == "done":
            task = service.complete(args.id)
            print(f"Completed {_format_task(task)}")
        elif args.command == "rm":
            service.remove(args.id)
            print(f"Removed task {args.id}")
        elif args.command == "update":
            task = service.update(
                args.id,
                title=args.title,
                priority=args.priority,
                due_date=args.due,
                clear_due_date=args.clear_due,
            )
            print(f"Updated {_format_task(task)}")
    except (ValueError, TaskNotFound) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
