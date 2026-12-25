# PolyProp Research • Three studies of Polymarket data

23 December 2026 · [All studies](https://polyprop.app/research) · [Press room](https://polyprop.app/press)

These analyses ask how often leaderboard positions persist, how a change in entry price affects a historical simulation and how forecast errors change as prices move. Each study has an independent, versioned public input. No accounts are joined across sources. The charts and CSVs contain only aggregate results.

## Reproduce the analysis

Use Python 3.10 or newer with assertions enabled. No API key or external Python packages are needed. Unpack the files into one directory. Run the following commands in that directory. Each study reads the public archive at the revision specified in the script and replaces its matching results CSV.

```sh
python leaders.py
python entry_cost.py
python favorites.py
python verify.py
```

For an offline consistency check on the supplied results run only `python verify.py`. To recompute from downloaded source files, give each analysis script `--data PATH`. For leaders, PATH is the archive’s snapshots directory containing the four dated folders. For the other two scripts, PATH is the directory containing the relevant input CSV. Paths and URLs below identify the exact inputs. Source availability depends on the archives.

The PNG charts are 1600 × 900. Editable SVGs accompany them. Optional regeneration uses Node.js with the `sharp` module available and the command `node charts.cjs`. Supply the Arial font or a compatible fallback. The CSVs contain numerical summary tables for further analysis.

## 1. [Who stays in Polymarket’s top 100?](https://polyprop.app/prediction-markets/polymarket-leaderboard)

![Wallets on all observed lists to date](leaders.png)

4 of the original top 100 wallets by weekly P&L appeared on all four lists. 38 of the original volume leaders did. A lower rank can still mean a profit. In the overall volume rankings, 170 of 400 appearances reported negative P&L. Those appearances came from 202 distinct wallets in total. The study cannot estimate the share of all traders who made money.

**Input.** [smallyunet’s snapshots](https://github.com/smallyunet/polymarket-leaderboard-x/tree/0c66e23058b4a8682e8ac14c4cdab8b2969a4952/data/snapshots) of the Polymarket Data API, 24 June and 2, 10 and 18 July 2026 UTC. Select OVERALL, SPORTS and CRYPTO, time period WEEK, sort by PNL or VOL. Each of 24 lists contributes its first 100 rows to the main analysis. The first 50 rows give a single-page check. The underlying archive includes public wallet identifiers, which the script uses for matching only.

**Columns.** In `leaders.csv`, repeat counts matches with the preceding date. Always counts the intersection up to and including the given date. Unique counts the corresponding union. Both counts same-date membership in the two rankings. The 25-to-100 fields count wallets from the prior top 25 in the next top 100. Negative and zero counts come from the volume files. Blank entries mean no comparison applies.

**Data quality.** July 18 contains duplicate wallets below the retained cutoffs, including two repeats across the 100/101 boundary. Every retained list passes internal uniqueness, ordering, rank and cutoff checks. Amounts differ between the two sort orders for 13 of 18 overlapping wallets in the overall lists that day. No sign changes occurred. The first three dates alone give 10 versus 53. The archive is a set of paginated observations, not a synchronized ledger.

## 2. [Can two cents turn a winning month into a loss?](https://polyprop.app/prediction-markets/polymarket-copy-trading-costs)

![Positive monthly results under two entry assumptions](entry_cost.png)

201 of 728 positive simulated monthly results turned negative when the assumed entry price rose from one to three cents above the observed price. One rounded to zero. The same sport-specific wallet IDs and simulated buys enter both scenarios. We use the first eligible month for each sport and ID after requiring at least 20 copies during the test. The 1,842 IDs account for 184,590 simulated purchases.

**Input and attribution.** [OrcaLayer Research](https://github.com/orcalayer/polymarket-copy-trading-whales-backtest/blob/b1e26cbb94d78056dd0b57f845087d04cf236554/data/wallets_walkforward.csv), October 2026, `wallets_walkforward.csv`, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). PolyProp selected, paired, regrouped and charted the supplied results. See [the source methodology](https://github.com/orcalayer/polymarket-copy-trading-whales-backtest/tree/b1e26cbb94d78056dd0b57f845087d04cf236554). It models a $10 entry, fees and settlement on historical Polymarket sports trades. The original full trade reconstruction is outside this kit.

**Columns.** In `entry_cost.csv`, first selects the earliest eligible test month within each sport and ID. All keeps repeat months. The date columns are bounds with possible gaps. The +1¢ and +3¢ columns count positive results under each price assumption. To loss and to zero count sign changes from a positive result using the reported precision. Divide to loss by positive at +1¢ for the conditional percentage.

**Limits.** We omit the partial October 2026 period. Outcomes are reported to three decimal places. Sport IDs are local to each sport. The activity filter is retrospective. MLB dominates the sample. Real execution, unobserved fees and available depth could differ. No trader pass rate is implied.

## 3. [What happens when the favorite changes on Polymarket?](https://polyprop.app/prediction-markets/polymarket-favorite-flips)

![Contracts changing favorite and their contribution to forecast improvement](favorites.png)

57 of 818 paired markets changed favorites. Those contracts contributed 26.51391375 of the net 29.365914 reduction in summed squared errors. The later favorite won in 50 of 57. This is a retrospective grouping that cannot identify the changes in advance.

**Input.** [Stephen Laffey’s price sample](https://github.com/SLaffey24/prediction-market-calibration/blob/c284d8cf74e7868ce314a5f424e076fed3cb0d2c/data/sample/markets.csv), `markets.csv`, derived from Polymarket Gamma and CLOB. The source selects high-volume resolved binary markets. [The collection script](https://github.com/SLaffey24/prediction-market-calibration/blob/c284d8cf74e7868ce314a5f424e076fed3cb0d2c/scripts/download_polymarket.py) targets 7 days and 1 day before the last available quote with a tolerance of two days, strictly earlier than the anchor. The anchor can differ from event and settlement times.

**Columns.** `favorites.csv` splits the paired sample into flips, stable favorites and contracts with a 50¢ tie. A win requires that the side strictly above 50¢ won. SSE is the sum of squared differences between the Yes price and binary outcome. Divide by n for the Brier score. Subtract later SSE from earlier SSE separately for the flip and full samples, then divide those differences. Across 288 single-date exclusions the contribution ranged from 88.75% to 91.36%. The range describes sensitivity. Contracts can be correlated.

## Citation

Cite the relevant PolyProp article, publication date and underlying archive. Preserve the original provider credit alongside any chart, including the OrcaLayer Research attribution and [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) notice for the sports data. The archive contains no raw market files or wallet addresses. No endorsement by Polymarket or the archive authors is implied.
