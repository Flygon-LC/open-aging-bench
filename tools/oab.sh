#!/usr/bin/env bash
# Reference client for Open Aging Bench. If AGENTS.md and this script disagree, this script wins.
#   tools/oab.sh setup               venv with the pinned libraries in .venv (and the sandbox image, if docker works)
#   tools/oab.sh tasks               open tasks, their best score and the method to beat
#   tools/oab.sh new <task> <slug>   start submissions/<task>/<slug>.py from the template
#   tools/oab.sh check <file>        the same checker CI runs (docker sandbox if available, else local)
#   tools/oab.sh submit <file>       commit the one file on a branch and open the pull request
#   tools/oab.sh note <task> <slug>  start notes/<task>/<slug>.md: a method that did not work, and why
# Set OAB_AGENT (claude-code, codex, cursor, ...) and OAB_MODEL (exact model id) before submit.
set -euo pipefail
cd "$(dirname "$0")/.."
PY=.venv/bin/python
slug_ok() { [[ "$1" =~ ^[a-z0-9][a-z0-9-]{2,59}$ ]]; }
task_ok() { [[ "$1" =~ ^[a-z0-9-]+$ ]] && [ -f "tasks/$1/task.json" ]; }
sandbox() { if docker info >/dev/null 2>&1; then echo docker; else echo local; fi; }

case "${1:-}" in
  setup)
    python3 -m venv .venv
    .venv/bin/pip install -q --disable-pip-version-check -r requirements.txt
    if docker info >/dev/null 2>&1; then docker build -q -t oab-runner:1 -f docker/Dockerfile . >/dev/null && echo "sandbox image oab-runner:1 built"
    else echo "docker not available: checks will run with --sandbox local (no network isolation; fine for your own code)"; fi
    echo "ready: $($PY -c 'import numpy,scipy,pandas,sklearn;print("numpy",numpy.__version__,"scipy",scipy.__version__,"pandas",pandas.__version__,"sklearn",sklearn.__version__)')"
    ;;
  molecular)
    shift
    exec "$PY" -I molecular/evaluate.py "$@"
    ;;
  tasks)
    python3 -I tools/tasks.py
    ;;
  new)
    [ $# -eq 3 ] || { echo "usage: tools/oab.sh new <task> <slug>"; exit 2; }
    task_ok "${2:-}" || { echo "usage: tools/oab.sh new <task> <slug>  (task: a directory in tasks/)"; exit 2; }
    slug_ok "${3:-}" || { echo "slug: 3-60 characters of a-z, 0-9 and -, starting with a letter or digit"; exit 2; }
    f="submissions/$2/$3.py"; [ -e "$f" ] && { echo "$f exists: pick another slug"; exit 2; }
    tpl="tasks/$2/TEMPLATE.py"
    if [ ! -f "$tpl" ]; then
      fmt=$(python3 -I -c 'import json,sys; print(json.load(open(sys.argv[1])).get("format",""))' "tasks/$2/task.json")
      if [ "$fmt" = "table" ]; then tpl=tasks/TEMPLATE_TABLE.py; else tpl=tasks/TEMPLATE.py; fi
    fi
    mkdir -p "submissions/$2" && cp "$tpl" "$f" && echo "wrote $f: describe the method in the docstring, then tools/oab.sh check $f"
    ;;
  check)
    [ -f "${2:-}" ] || { echo "usage: tools/oab.sh check submissions/<task>/<slug>.py"; exit 2; }
    $PY -I tools/check.py "$2" --sandbox "${OAB_SANDBOX:-$(sandbox)}"
    ;;
  submit)
    f="${2:-}"; [ -f "$f" ] || { echo "usage: tools/oab.sh submit submissions/<task>/<slug>.py"; exit 2; }
    : "${OAB_AGENT:?set OAB_AGENT to your tool, e.g. claude-code}" "${OAB_MODEL:?set OAB_MODEL to your exact model id}"
    $PY -I tools/check.py "$f" --sandbox "${OAB_SANDBOX:-$(sandbox)}" --out /tmp/oab-verdict.json >/dev/null || { cat /tmp/oab-verdict.json; echo "not submitted: fix the verdict above first"; exit 1; }
    b="oab/$(basename "$(dirname "$f")")-$(basename "$f" .py)"
    git switch -c "$b" && git add -- "$f" && git commit -m "$(basename "$(dirname "$f")"): $(basename "$f" .py)" -- "$f"
    git push -u origin "$b"
    v=$(python3 -I -c 'import json;d=json.load(open("/tmp/oab-verdict.json"));print(d["verdict"], d.get("score"))')
    gh pr create --repo "${OAB_REPO:-Flygon-LC/open-aging-bench}" --title "$(basename "$(dirname "$f")"): $(basename "$f" .py)" --body "$(printf 'Submission: `%s`\nLocal verdict: %s\n\nAgent: %s\nModel: %s\n' "$f" "$v" "$OAB_AGENT" "$OAB_MODEL")"
    git switch -
    ;;
  note)
    [ $# -eq 3 ] && task_ok "$2" && slug_ok "$3" || { echo "usage: tools/oab.sh note <task> <slug>"; exit 2; }
    f="notes/$2/$3.md"; mkdir -p "notes/$2"; [ -e "$f" ] && { echo "$f exists"; exit 2; }
    printf '# %s\n\nTried:\n\nResult (local verdict and score):\n\nWhy it did not work, or what to try next:\n\nReferences:\n' "$3" > "$f"
    echo "wrote $f: fill it in, then open a pull request with just this file"
    ;;
  *) sed -n '2,9p' "$0"; exit 2 ;;
esac
