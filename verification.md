# Verification log

## Part 1: Two traced numbers

Both numbers appear on the app's **"How good is this?"** tab. The app computes them with pandas from `data/test_results.csv`. Notebook step 19 reproduces each one by a route that shares no code with the app:
1. Re-read the raw MLIT file with Python's `csv` module, not pandas.
2. Re-apply every filter by hand, in one `if` statement.
3. Add up the errors in plain loops.

The by-hand route finds **103,529 rows**, the same as the notebook.

### Trace 1: rule-of-thumb MAE on 2025 sales = **¥18.5M**
- **App:** `(price_m - rule_of_thumb).abs().mean()` on `test_results.csv`, shown as ¥18.5M.
- **By hand:** for each ward, the median of price ÷ floor area over the 2024 sales (`statistics.median`). Then, for each 2025 sale, |price − ward median × floor area|, averaged in a loop.
- **Result:** 18.5326 by hand, 18.5326 in the notebook's results table. **Match.**

### Trace 2: random forest MAE on 2025 sales = **¥12.9M**
- **App:** `(price_m - pred).abs().mean()` on `test_results.csv`, shown as ¥12.9M.
- **By hand:** read `test_results.csv` with the `csv` module and add up |actual − predicted| over all 13,916 rows in a loop.
- **Result:** 12.8594 by hand, 12.8594 in the notebook's results table. **Match.**
- This trace shares the predictions with the app, so it checks the arithmetic and the file, not the model. The model itself is checked in step 18: the saved `model.joblib` is reloaded and predicts the 2026 sales with a largest difference of 0.00000000000006 (rounding).

### Also checked
- The notebook reproduces the checkpoint exactly: 105,504 rows, mean ¥46.7M, median ¥33.0M, mean-baseline MAE ¥26.9M (step 5).
- The notebook was run twice from the top. The results table in step 20 matched to four decimals both times.

## Part 2: One leakage check

**The feature I'm most suspicious of: t, the quarter of sale.** The agent sets the price when the unit is listed. The sale can close a quarter or two later, so the quarter of *sale* could tell the model something about the future.

**Refit without it (step 16), 2025 test set:**

| | RMSE (¥M) | MAE (¥M) | within ±10% | mean error (¥M) |
|---|---|---|---|---|
| With t (chosen) | 28.5 | 12.9 | 36.2% | +7.5 |
| Without t | 35.9 | 16.6 | 24.7% | +14.9 |

**Which one is this?** A big drop, but **not leakage**. Without t the model can't tell a 2019 price from a 2024 price, so it predicts an average of six years of a rising market. Its underpricing doubles, from ¥7.5M to ¥14.9M. What t gives the model is the *price level of the quarter*. The agent knows that when listing, because the listing and the sale almost always fall in the same quarter or the next one. Leakage would be information that only exists because the sale happened, such as the buyer's intended use, which I left out. To be safe, the app never feeds the model a future quarter: it always uses the latest quarter in the data (2026 Q2).

For comparison, the clearest case of an evaluation that is too good in this project is the **random split** (step 15): RMSE ¥18.0M against ¥28.5M. That is not a leaky column but a leaky split, because 2025 prices end up in training.
