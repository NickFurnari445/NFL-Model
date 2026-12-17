# FieldIQ game models v1.0.0

Run these commands from the project root in PowerShell. On a fresh checkout first follow the [collection guide](../README.md) for the Python environment.

```powershell
python/.venv/Scripts/python python/update.py
python/.venv/Scripts/python python/feature_engineering/build.py
python/.venv/Scripts/python python/backtesting/run.py
python/.venv/Scripts/python python/backtesting/tests.py
npm run lint
npx tsc --noEmit
npm run build
node scripts/smoke.mjs
node scripts/historical-smoke.mjs
npm run dev
```

Skip the first two commands when replaying an existing store. run.py refits all origins, writes a new immutable prediction batch and refreshes the public files. report.py regenerates the readable review from the existing exports. Do not run updates and training concurrently. Publish src/data/forecasts.json and public/backtests together after tests. Neither Python nor the private archive belongs on Vercel. Chrome testing accepts CHROME_PATH. The dashboard is a static forecast snapshot and needs a refresh after games or lineup changes.

## Evidence, timing and replay

The [feature guide](../feature_engineering/README.md) defines UTC cutoffs and formulas. The source archive uses local SHA-256 content addressing with exclusive creation. Raw objects are the decoded nflreadpy Parquet representation. The GitHub release asset ID plus its update timestamp is the upstream version, not proof of initial publication. Source manifests in python/vintages/sources retain applicable season and week keys where supplied, exact retrieval time, checksum and previous content hash on revision. Null publication dates are intentional. Processed and feature manifests map working paths to immutable objects. Generated time for the feature batch uses the latest research table modification time. The archive starts with Phase 4. Earlier retrievals cannot be recreated without earlier source files.

Each input manifest links a feature vintage, code blobs, policy hash, model-state identifier, predictor, target and fixture snapshots. A forecast batch records generation time, retrieval bound, as-of cutoff, forecast version, QB assumptions and intervals. Its individual cutoff field is the fixture kickoff. Forecast capture must precede kickoff. The model ID identifies exact refits within the same version. Historical predictions are never rewritten. Each rerun creates a new batch, even for the same games. To retrieve an archived batch read python/vintages/predictions/RECORD.json using the record in src/data/forecasts.json. Follow snapshot to inputs/SNAPSHOT.json and model_id to models/MODEL_ID.json. Objects live under objects/SHA256. Copy the archive to durable storage externally for disaster recovery. Local append-only behavior is application-enforced, not operating-system write protection.

Three evaluation classes are separate.

- **Verified** requires a captured batch with source retrieval at or before cutoff, creation before a subsequently observed kickoff and a finalized result. Use the last eligible batch per game, model and version. The initial verified sample is empty. See reports/verified.json.
- **Reconstructed** uses earlier completed observations in the current revised archive. Historical dates and final labels can be revised. All historical model results shown on the website belong to this class.
- **Retrospective research** includes subsequently published charting. The historical scheme pages belong here. These data are excluded from the five competitive models.

No official archive of pregame injury, quote or confirmed starter announcements was available. Schedule home and away identifiers, venue and realized schedule chronology are assumed known for reconstruction. For the 27 completed games with missing or inconsistent kickoff evidence, the existing earlier-of-schedule-and-first-event rule is retained. The prior-game requirement is strict and uses the last recorded timestamp. Bye weeks add no synthetic game. Rest uses observed elapsed days between same-season kickoffs. The first rest differential each season can be missing. Neutral venues remove the home indicator. Both regular and postseason games are used for fitting and separated in reports. 2026 is incomplete.

## Model design

See [the decision audit](../reports/model_feature_audit.csv) for all Phase 3 definitions and [the model registry](data.py) for the exact group lists. One row per fixture in store/models/features.parquet contains both sides, differences and explicit missing flags. Its only identifier is game_id. Targets live in labels.parquet. The model-ready table also stages a play-by-play deep-pass interaction and team differences for future research. To avoid exact linear combinations the score models use the individual sides and only rest as a difference. No sportsbook, injury, pressure, delayed participation or FTN inputs are fitted. Comparable historical release timing for pressure is insufficient. CPOE, PROE and EPA are the supplied historical nflverse values and may reflect retrospective upstream estimation.

The two score regressions estimate home and away points independently, clipping only negative scores at zero. Margin equals home minus away. Home spread reverses the sign. Total equals their sum. A separate penalized logistic regression estimates conditional home-win probability on decided games. Regular-season tie probability is the observed training frequency. Both win probabilities are multiplied by one minus tie mass. Playoffs have no ties. No post-hoc probability recalibration uses evaluation data. A score pick and a probability pick can disagree.

- M0 uses pooled mean team scoring and half the mean home margin in non-neutral games as the adjustment. Its decision probability is the training home win frequency or half at neutral venues.
- M1 uses sequential Elo on a zero-centered 400-point scale. Historical home win equivalents against losses with one added to each set the season's home advantage in Elo units. Only completed games can change state. Ties count half. The validation grid crosses K in 12, 24 and 36 with offseason retention of 50%, 75% and 100%, and an optional log(1 + absolute margin) multiplier on non-ties. The initial untuned setting is 24, 75%, no multiplier. At each later validation origin select minimum prior validation mean squared error of the Elo expected score, counting ties half. Frozen choice entering 2025 is 24, 50%, multiplier enabled. OLS maps pregame rating advantage to scores and logistic regression maps it to decisions.
- M2 uses scoring, yards per play and turnover rates on both sides of the ball, season and last four, plus venue and rest differential.
- M3 uses season EPA, pass EPA, rush EPA, success, explosive rate, CPOE, sacks, PROE, neutral pace and possessions on both units, last-four EPA splits and success, venue and rest.
- M4 extends M3 with simultaneous ridge strength ratings for EPA, dropback EPA, rush EPA and success on both units. QB inputs use team performance during earlier starts by the assumed QB in the current and previous season. They measure dropback EPA, offensive success and prior starts. Returning target share is the fraction of targets in the previous four team games credited to tracked skill players who appeared offensively or received targets in the most recent game, subject to overrides. It measures continuity, not confirmed availability.

Training-only medians fill missing numerics. Drop all-missing and constant columns using training rows. Center and divide by training population SD. Scores use sum-of-squares ridge penalty 50 for M2–M4. Logistic models use summed negative log likelihood with squared coefficient penalty 10/2. Intercepts are unpenalized. Penalties were fixed before inspection of holdouts. VIF is 1/(1−R²) from regressing each standardized input on the others. Singular values are marked null or singular. Multiple early-season missing flags coincide. Regularization stabilizes fits, but individual coefficients can be highly unstable. These are statistical associations.

## Evaluation protocol

Annual expanding, rolling origins train on 2016 through the preceding season. The first evaluation origin is 2021. Validation advances through 2024. Auxiliary 2018–20 forward predictions seed the initial uncertainty distribution. Each origin takes the 10th and 90th percentiles of prior out-of-sample actual-minus-predicted errors separately for each score, margin and total. These are marginal 80% empirical intervals with no guarantee of conditional coverage. From 2025, freeze fitted coefficients, preprocessing, interval distributions and chosen settings at the end of 2024. Dynamic features and Elo state continue after games finish, including earlier holdout games. No holdout labels select weights, features, transformations or hyperparameters.

Straight-up accuracy compares the larger win probability to the winner, excluding tied results and assigning half credit to identical picks. Home Brier treats a tie as a non-home-win. brier3 is the sum of squared three-class errors. Log loss uses natural logs and a numerical floor of 1e-12. Calibration bins use ten-point home probability intervals. Confidence bins use the larger win probability. Favorite and underdog categories use the archived point-spread sign. Archived home margin is spread_line, positive for home favorites. Benchmark prices lack quote timestamps and support neither opening/closing claims nor return calculations. Scores are in points. Bias is forecast minus actual. Residual quantiles use the opposite sign. Group ablation is validation-only, with all regressions refitted after removing each group. Positive error differences indicate that removal hurt the metric.

## Manual changes

Copy python/overrides.example.json to python/overrides.json. Add one object per affected team and fixture using the following shape. The values below are placeholders. Use actual GSIS IDs, a verifiable provenance note and timezone-aware timestamp. The latest applicable entry replaces the whole team scenario. Omit qb to retain the last known starter or supply null for unknown. Out and available affect the M4 returning-target proxy only. New players with no historical targets receive no invented workload. Overrides never edit earlier records or alter hindcasts.

```json
[
  {
    "game_id": "SEASON_WEEK_AWAY_HOME",
    "team": "TEAM",
    "qb": "GSIS_ID",
    "out": [],
    "available": [],
    "source": "Evidence reference",
    "author": "Analyst",
    "as_of": "YYYY-MM-DDTHH:MM:SS+00:00"
  }
]
```

Run the forecast command and checks again. The public website receives only the override indicator and QB name, while provenance is retained in the private archive. Model outputs are for evaluation. See the [generated completion report](../reports/baseline_evaluation.md).
