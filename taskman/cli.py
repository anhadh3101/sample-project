"""Command-line interface for taskman."""

from __future__ import annotations

import argparse
import sys

from .service import TaskService, TaskNotFound, InvalidFilter
from .storage import Store

_PRIORITY_CHOICES = ("low", "medium", "high")

_OVERDUE_MARKER = " [OVERDUE]"


def _format_task(task) -> str:
    mark = "x" if task.done else " "
    parts = [f"[{mark}] {task.id}: {task.title}"]
    parts.append(f"  priority={task.priority}")
    if task.due_date:
        due = f"  due={task.due_date}"
        if task.is_overdue:
            due += _OVERDUE_MARKER
        parts.append(due)
    return "".join(parts)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="taskman", description="A small task manager.")
    sub = parser.add_subparsers(dest="command", required=True)

    # add
    p_add = sub.add_parser("add", help="add a new task")
    p_add.add_argument("title", help="task title")
    p_add.add_argument(
        "-p", "--priority",
        choices=_PRIORITY_CHOICES,
        default="medium",
        help="priority level (default: medium)",
    )
    p_add.add_argument(
        "-d", "--due",
        metavar="DATE",
        default=None,
        help="due date: YYYY-MM-DD, DD/MM/YYYY, 'today', or 'tomorrow'",
    )

    # list
    p_list = sub.add_parser("list", help="list tasks")
    p_list.add_argument(
        "-p", "--priority",
        choices=_PRIORITY_CHOICES,
        default=None,
        help="filter by priority",
    )
    status_group = p_list.add_mutually_exclusive_group()
    status_group.add_argument(
        "--pending", action="store_true", help="show only incomplete tasks"
    )
    status_group.add_argument(
        "--done", action="store_true", help="show only completed tasks"
    )
    p_list.add_argument(
        "--overdue", action="store_true", help="show only overdue tasks"
    )
    p_list.add_argument(
        "--sort",
        choices=("id", "priority", "due_date"),
        default="id",
        help="sort field (default: id)",
    )
    p_list.add_argument(
        "--desc", action="store_true", help="reverse sort order"
    )

    # done
    p_done = sub.add_parser("done", help="mark a task complete")
    p_done.add_argument("id", type=int, help="task id")

    # rm
    p_rm = sub.add_parser("rm", help="remove a task")
    p_rm.add_argument("id", type=int, help="task id")

    # update
    p_up = sub.add_parser("update", help="edit an existing task")
    p_up.add_argument("id", type=int, help="task id")
    p_up.add_argument("-t", "--title", default=None, help="new title")
    p_up.add_argument(
        "-p", "--priority",
        choices=_PRIORITY_CHOICES,
        default=None,
        help="new priority",
    )
    due_group = p_up.add_mutually_exclusive_group()
    due_group.add_argument("-d", "--due", metavar="DATE", default=None, help="new due date")
    due_group.add_argument(
        "--clear-due", action="store_true", help="remove the due date"
    )

    # overdue  (shorthand for `list --overdue --pending`)
    sub.add_parser("overdue", help="show all overdue tasks")

    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    service = TaskService(Store())

    try:
        if args.command == "add":
            task = service.add(args.title, priority=args.priority, due_date=args.due)
            print(f"Added {_format_task(task)}")

        elif args.command == "list":
            tasks = service.list_tasks(
                priority=args.priority,
                only_pending=args.pending,
                only_done=args.done,
                only_overdue=args.overdue,
                sort_by=args.sort,
                ascending=not args.desc,
            )
            if not tasks:
                print("No tasks.")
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

        elif args.command == "overdue":
            tasks = service.get_overdue()
            if not tasks:
                print("No overdue tasks.")
            for task in tasks:
                print(_format_task(task))

    except (ValueError, TaskNotFound, InvalidFilter) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
