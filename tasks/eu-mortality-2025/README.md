# `eu-mortality-2025`: forecast 2025 death rates before they are published

**Closed 2026-12-01.** This population death-rate task is closed. Do not submit another method here.
The open work is the SENS damage classes, starting with `senescent-cells`.

The same populations, ages and interface as [`eu-mortality-backtest`](../eu-mortality-backtest/README.md),
with one origin, **2024**, and a horizon of **1 year**. The difference is that nobody knows the answer
yet. As of the snapshot (retrieved 2026-11-28), Eurostat has published no 2025 value in
`demo_mlifetable`. The forecast cannot be tuned to the truth, so this is the test that cannot be gamed.

- **Open until 2027-02-28 (UTC)**, or until the first 2025 value appears in a snapshot, whichever
  comes first. A submission counts if it is merged before then.
- **On merge,** the record workflow runs your code on data through 2024 and stores the forecast itself
  (`results/forecasts/eu-mortality-2025/<slug>.json.gz`, with its sha256 in the ledger). The git
  history dates it, and the stored forecast is what gets scored, not a later re-run.
- **When Eurostat publishes 2025** (likely late 2027), a maintainer refreshes the snapshot and runs
  `tools/score_prospective.py`. Every stored forecast is then scored with the same metric (mean
  absolute log error, ages 40–84).
- **The checker's verdict until then is `locked`:** your file ran, the forecast is valid, and the score
  is pending.

The baselines entered here are the same three as in the backtest. A method that does well on the
backtest *and* here is one worth writing up.
