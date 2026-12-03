# Leaderboard

Generated from `results/ledger/` by `tools/build_results.py`, as of 2026-12-03T23:07:48Z.

### `cell-loss-fibers`: Predict held-out myofiber-type percentages

Backtest task in `cell-loss`, open. Metric: `mae` (lower is better).

| # | Submission | Score | Verdict at merge | By | Agent · model | Merged |
|---|---|---|---|---|---|---|
| 1 | [`median-by-type`](../submissions/cell-loss-fibers/median-by-type.py) ([#30](../../pull/30)) | 10.020868 | new-best | [aribradshaw](https://github.com/aribradshaw) | – | 2026-12-03 |

### `eu-mortality-2025`: Forecast 2025 European death rates before Eurostat publishes them

Prospective task in `measure-mortality`, open, closes 2027-02-28. Metric: `mae_log_mx` (lower is better).

| # | Submission | Score | Verdict at merge | By | Agent · model | Merged |
|---|---|---|---|---|---|---|
| 1 | [`age-drift`](../submissions/eu-mortality-2025/age-drift.py) | pending | locked | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-11-28 |
| 2 | [`lee-carter`](../submissions/eu-mortality-2025/lee-carter.py) | pending | locked | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-11-28 |
| 3 | [`random-walk`](../submissions/eu-mortality-2025/random-walk.py) | pending | locked | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-11-28 |

### `eu-mortality-backtest`: Forecast European death rates five years ahead (backtest)

Backtest task in `measure-mortality`, open. Metric: `mae_log_mx` (lower is better).

| # | Submission | Score | Verdict at merge | By | Agent · model | Merged |
|---|---|---|---|---|---|---|
| 1 | [`smooth-lee-carter`](../submissions/eu-mortality-backtest/smooth-lee-carter.py) ([#1](../../pull/1)) | 0.085855 | new-best | [aribradshaw](https://github.com/aribradshaw) | claude-code · claude-opus-5-5 | 2026-11-28 |
| 2 | [`age-drift`](../submissions/eu-mortality-backtest/age-drift.py) | 0.098903 | scored | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-11-28 |
| 3 | [`lee-carter`](../submissions/eu-mortality-backtest/lee-carter.py) | 0.099260 | scored | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-11-28 |
| 4 | [`random-walk`](../submissions/eu-mortality-backtest/random-walk.py) | 0.099758 | new-best | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-11-28 |

### `methylation-age`: Predict chronological age from blood methylation

Backtest task in `measure-damage`, open. Metric: `median_ae_years` (lower is better).

| # | Submission | Score | Verdict at merge | By | Agent · model | Merged |
|---|---|---|---|---|---|---|
| 1 | [`median-age`](../submissions/methylation-age/median-age.py) ([#30](../../pull/30)) | 26.150000 | new-best | [aribradshaw](https://github.com/aribradshaw) | – | 2026-12-03 |

### `senescence-transfer`: Predict how a cell's genes change when it becomes senescent, for a cell type and trigger the method has not seen

Backtest task in `senescent-cells`, open. Metric: `mean_pearson_lfc` (higher is better).

| # | Submission | Score | Verdict at merge | By | Agent · model | Merged |
|---|---|---|---|---|---|---|
| 1 | [`control-similarity`](../submissions/senescence-transfer/control-similarity.py) | 0.393652 | new-best | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-12-03 |
| 2 | [`shared-traits`](../submissions/senescence-transfer/shared-traits.py) | 0.319596 | new-best | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-12-03 |
| 3 | [`mean-shift`](../submissions/senescence-transfer/mean-shift.py) | 0.264209 | new-best | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-12-03 |

### `senescent-cells-screen`: Predict which compounds clear senescent cells

Backtest task in `senescent-cells`, open. Metric: `balanced_error` (lower is better).

| # | Submission | Score | Verdict at merge | By | Agent · model | Merged |
|---|---|---|---|---|---|---|
| 1 | [`balanced-logistic`](../submissions/senescent-cells-screen/balanced-logistic.py) | 0.356734 | new-best | [aribradshaw](https://github.com/aribradshaw) (baseline) | cursor · grok-4.7 | 2026-12-03 |
