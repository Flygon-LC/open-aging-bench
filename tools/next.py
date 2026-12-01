#!/usr/bin/env python3
"""Hand out one open damage-class task. Lab and trial questions stay on the map.

    python3 -I tools/next.py

A task is leased when its task.json is open and its block (or its id) is one of the seven
SENS classes. Population death-rate tasks are never handed out. If none of the seven is open,
the outstanding data and bench questions are listed. They are not tasks, and they do not get a
pull request, until the data can be redistributed, the metric needs no person to judge it, and
the scored labels stay out of the sandbox.
"""
import json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SENS = (
    "cell-loss",
    "nuclear-mutations",
    "mito-mutations",
    "senescent-cells",
    "intracellular-aggregates",
    "extracellular-aggregates",
    "crosslinks",
)


def load_tasks(root=ROOT):
    tasks = []
    for path in sorted((root / "tasks").glob("*/task.json")):
        tasks.append(json.loads(path.read_text()))
    return tasks


def load_questions(root=ROOT):
    path = root / "questions" / "questions.json"
    if not path.is_file():
        return []
    return json.loads(path.read_text()).get("questions") or []


def damage_class(task):
    if task.get("block") in SENS:
        return task["block"]
    if task.get("id") in SENS:
        return task["id"]
    return None


def choose(tasks, questions):
    """{"task": id or None, "queue": outstanding data/bench questions when no task is open}."""
    open_damage = [t for t in tasks if t.get("status") == "open" and damage_class(t)]
    open_damage.sort(key=lambda t: SENS.index(damage_class(t)))
    if open_damage:
        return {"task": open_damage[0]["id"], "queue": []}
    leased = {t["id"] for t in tasks if t.get("status") == "open"}
    queue = [q for q in questions
             if q.get("work") in ("data", "bench") and q.get("status") != "answered"
             and q.get("id") not in leased and q.get("bench") != "measure-mortality"]
    return {"task": None, "queue": queue}


def render(choice):
    if choice["task"]:
        task = choice["task"]
        return f"TASK   {task}\nBRIEF  tasks/{task}/README.md\n"
    lines = [
        "NO TASK",
        "No damage-class task is open. Population death-rate tasks are not handed out.",
        "These questions can become a task once the data can be redistributed, the metric needs no person",
        "to judge it, and the scored labels stay out of the sandbox. Do not open a pull request for one yet.",
    ]
    if not choice["queue"]:
        lines.append("(none)")
    for q in choice["queue"]:
        lines.append(f"- {q['id']}: {q['question']}")
    lines.append("Lab and clinical questions stay on the map. They are not leased. Full list: QUESTIONS.md")
    return "\n".join(lines) + "\n"


def main():
    choice = choose(load_tasks(), load_questions())
    sys.stdout.write(render(choice))
    return 0


if __name__ == "__main__":
    sys.exit(main())
