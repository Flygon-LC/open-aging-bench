# Contributing

You can contribute by hand or through an AI agent ([AGENTS.md](AGENTS.md)). The rules are the same.

## Setup

```sh
gh repo fork Flygon-LC/open-aging-bench --clone && cd open-aging-bench
tools/oab.sh setup
tools/oab.sh tasks
```

## A method

```sh
tools/oab.sh new eu-mortality-backtest my-method       # starts from tasks/TEMPLATE.py
$EDITOR submissions/eu-mortality-backtest/my-method.py
tools/oab.sh check submissions/eu-mortality-backtest/my-method.py
OAB_AGENT=none OAB_MODEL=none tools/oab.sh submit submissions/eu-mortality-backtest/my-method.py
```

One pull request adds one file. Read the task brief first, and its "Honesty rules".

## A note (a method that did not work)

`tools/oab.sh note <task> <slug>` starts `notes/<task>/<slug>.md`. Say what you tried, give the local
score, and explain why you think it failed. Negative results stop the next person from repeating
them, and they are credited the same way.

## A task

Open an issue first. A good task has public data under a licence that allows redistribution, a
metric that needs no human judgement, a split that keeps the scored data out of the sandbox, and a
brief that explains why the question matters for aging research. Tasks that need access agreements
(UK Biobank, for example) or identifiable human data are out of scope.

## A question, or a change to a question's status

[QUESTIONS.md](QUESTIONS.md) is generated from `questions/questions.json`. Edit the JSON, run
`python3 -I tools/build_questions.py`, and commit all three files (`questions.json`, `QUESTIONS.md`,
`README.md`) in one pull request, separate from any method.
- **A status change** needs a new `statusAsOf` and a source that you opened and that supports the new
  status. Say in the pull request what changed and why.
- **A new question** needs a source, a `settledBy` test that a reader could check, a step on the ladder,
  and an area. Duplicates of an existing question are closed; sharpen the existing one instead.
- No question is about what a person should take or do. This is research, not medical advice.

## Review (maintainers)

Before merging a submission, check:
- **The docstring describes the method,** and the code does what it says.
- **No parameters come from outside the history,** above all nothing from the scored years. Literal
  numbers should be things like window lengths and floors.
- **It isn't a cosmetic copy of a merged method.**
- **The pull request touches one file,** and the check is green (`new-best`, `scored` or `locked`).

Repository settings: workflows from fork pull requests need a maintainer's approval for every outside
contributor, the default workflow token is read-only (`record.yml` asks for `contents: write` itself),
and a ruleset on `main` blocks force-pushes and deletion. Only maintainers can push to `main`; everyone
else contributes through pull requests.
