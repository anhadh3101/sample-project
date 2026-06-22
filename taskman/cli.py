"""Command-line interface for taskman."""

from __future__ import annotations

import argparse
import sys

from .service import TaskService, TaskNotFound, DependencyCycle
from .storage import Store


def _format_task(task, indent: int = 0) -> str:
    mark = "x" if task.done else " "
    prefix = "  " * indent
    # SUB-1 rollup NOT shown: parent line has no "(N/M done)" progress indicator.
    line = f"{prefix}[{mark}] {task.id}: {task.title}"
    if task.depends_on:
        line += f"  [needs: {', '.join(str(i) for i in task.depends_on)}]"
    return line


def _print_tree(task, indent: int = 0) -> None:
    print(_format_task(task, indent))
    for sub in task.subtasks:
        _print_tree(sub, indent + 1)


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

    # subtask
    p_sub = sub.add_parser("subtask", help="add a subtask to an existing task")
    p_sub.add_argument("parent_id", type=int, help="id of the parent task")
    p_sub.add_argument("title", help="subtask title")

    # depends-on
    p_dep = sub.add_parser("depends-on", help="declare that a task depends on another")
    p_dep.add_argument("task_id", type=int, help="the task that is blocked")
    p_dep.add_argument("dep_id", type=int, help="the task it depends on")

    # undepend
    p_undep = sub.add_parser("undepend", help="remove a dependency between tasks")
    p_undep.add_argument("task_id", type=int)
    p_undep.add_argument("dep_id", type=int)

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
                _print_tree(task)

        elif args.command == "done":
            task = service.complete(args.id)
            print(f"Completed {_format_task(task)}")

        elif args.command == "rm":
            service.remove(args.id)
            print(f"Removed task {args.id}")

        elif args.command == "subtask":
            subtask = service.add_subtask(args.parent_id, args.title)
            print(f"Added subtask {_format_task(subtask)}")

        elif args.command == "depends-on":
            task = service.add_dependency(args.task_id, args.dep_id)
            print(f"Task {args.task_id} now depends on {args.dep_id}")

        elif args.command == "undepend":
            task = service.remove_dependency(args.task_id, args.dep_id)
            print(f"Removed dependency: {args.task_id} no longer needs {args.dep_id}")

    except (ValueError, TaskNotFound, DependencyCycle) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
