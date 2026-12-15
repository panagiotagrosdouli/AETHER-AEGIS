"""Validate the research dependency graph and list tasks with verified prerequisites."""
import argparse
import json
from pathlib import Path

STATES = {"planned", "in_progress", "blocked", "verified"}


def ready_tasks(tasks):
    by_id = {}
    for task in tasks:
        key = task["id"]
        if not isinstance(key, str) or not key or key in by_id:
            raise ValueError("Invalid or duplicate task ID")
        if task["status"] not in STATES:
            raise ValueError(f"Unknown status: {key}")
        if task["status"] == "verified" and not task.get("evidence"):
            raise ValueError(f"Verified task lacks evidence reference: {key}")
        if not isinstance(task["requires"], list):
            raise ValueError(f"Invalid prerequisites: {key}")
        by_id[key] = task

    visited, active = set(), set()

    def visit(key):
        if key in active:
            raise ValueError("Cyclic dependencies")
        if key in visited:
            return
        if key not in by_id:
            raise ValueError(f"Unknown prerequisite: {key}")
        active.add(key)
        for dependency in by_id[key]["requires"]:
            visit(dependency)
            if (by_id[key]["status"] == "verified"
                    and by_id[dependency]["status"] != "verified"):
                raise ValueError(f"Unverified dependency of verified task: {key}")
        active.remove(key)
        visited.add(key)

    for key in by_id:
        visit(key)
    return [
        task for task in tasks
        if task["status"] == "planned"
        and all(by_id[d]["status"] == "verified" for d in task["requires"])
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tasks", type=Path, default=Path("research/tasks.json"))
    args = parser.parse_args()
    data = json.loads(args.tasks.read_text(encoding="utf-8"))
    if data["schema_version"] != 1:
        raise ValueError("Unsupported task schema")
    print(json.dumps(ready_tasks(data["tasks"]), indent=2))


if __name__ == "__main__":
    main()
