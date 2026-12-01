# Leaderboard

Generated from `results/ledger/` by `tools/build_results.py`, as of 2026-11-28T19:46:02Z.

### `eu-mortality-2025`: Forecast 2025 European death rates before Eurostat publishes them

Prospective task, closed, closes 2027-02-28. Metric: `mae_log_mx` (lower is better).

| # | Submission | Score | Verdict at merge | By | Agent · model | Merged |
|---|---|---|---|---|---|---|
| 1 | [`age-drift`](../submissions/eu-mortality-2025/age-drift.py) | pending | locked | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-11-28 |
| 2 | [`lee-carter`](../submissions/eu-mortality-2025/lee-carter.py) | pending | locked | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-11-28 |
| 3 | [`random-walk`](../submissions/eu-mortality-2025/random-walk.py) | pending | locked | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-11-28 |

### `eu-mortality-backtest`: Forecast European death rates five years ahead (backtest)

Backtest task, closed. Metric: `mae_log_mx` (lower is better).

| # | Submission | Score | Verdict at merge | By | Agent · model | Merged |
|---|---|---|---|---|---|---|
| 1 | [`smooth-lee-carter`](../submissions/eu-mortality-backtest/smooth-lee-carter.py) ([#1](../../pull/1)) | 0.085855 | new-best | [aribradshaw](https://github.com/aribradshaw) | claude-code · claude-opus-5-5 | 2026-11-28 |
| 2 | [`age-drift`](../submissions/eu-mortality-backtest/age-drift.py) | 0.098903 | scored | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-11-28 |
| 3 | [`lee-carter`](../submissions/eu-mortality-backtest/lee-carter.py) | 0.099260 | scored | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-11-28 |
| 4 | [`random-walk`](../submissions/eu-mortality-backtest/random-walk.py) | 0.099758 | new-best | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-11-28 |

### `senescent-cells`: Predict held-out senolytic activity from published compound features

Backtest task, open. Metric: `balanced_mae` (lower is better).

No entries yet.
