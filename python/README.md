# Historical NFL data

After an import, run `python/.venv/Scripts/python python/feature_engineering/build.py` from the repository root. See the [Phase 3 guide](feature_engineering/README.md) for cutoffs, data limitations and web exports. Publish the generated files together only after tests pass.

From the repository root with Python 3.13 and PowerShell, create the environment once.

```powershell
python -m venv python/.venv
python/.venv/Scripts/python -m pip install -r python/requirements.txt
```

Refresh the local data and website summary with the following command.

```powershell
python/.venv/Scripts/python python/update.py
```

The stages can also run separately with the same interpreter. Run collection/fetch.py for the network step, collection/process.py for an offline rebuild and collection/verify.py for reconciliation. Avoid concurrent runs. Review output before committing. A failed network inventory leaves the prior snapshot in place. A failed file produces a partial report and nonzero exit. Fix failures and rerun before publishing.

## Data lineage

- fetch.py inventories [nflverse releases](https://github.com/nflverse/nflverse-data/releases), then uses the nflreadpy downloader on named assets. Credentials and paid APIs are unnecessary. An unchanged release asset ID, update time and local SHA-256 permit reuse. Revisions and new seasons trigger downloads. Combined NGS, schedule and ID files refresh as units. Raw Parquet stores the decoded source frame. The hash identifies this local encoding, not the remote byte stream.
- reports/inventory.json and imports.json record discovery time, files, URLs, release IDs, update times, retrieval times and hashes. Keep a separate archive of raw files and sidecars for exact historical replay. Remote releases are mutable and a refresh replaces superseded files. The pipeline rebuilds derived partitions to reflect crosswalk and schema changes. Only consume files listed by the current run, as obsolete local partitions can remain.
- processed/ contains one normalized Parquet file per imported file. Season scope starts in 2016 except for the player reference. Schedules contain future games. NGS week 0 represents aggregate results and must be excluded from weekly features. Rosters are season-level, not weekly membership histories. Preserve actual team on each row, especially after trades. No player name matching.
- Use *_std for normalized franchises including SD → LAC, OAK → LV and LAR/STL → LA. Empty values mean unknown. Original names and IDs remain. player_key holds a GSIS identifier or null. Snaps join PFR identifiers only through unique crosswalk matches. Participation player lists stay in source format. No synthetic week is assigned to timestamped depth charts. Participation season uses the release year and week uses the game identifier.
- reports/profiles.json covers field types, null-like counts, candidate keys, repeated keys and exact duplicate counts by year. Duplicate key groups are saved separately under processed/duplicates-*. Records are retained. Read *_out_of_range flags before calculating rates. Repeated identifiers can indicate distinct positions or report revisions. Never blindly deduplicate. Missing key counts include every component of the candidate key.
- reports/availability.md and categories.json cover measured field availability, provider cadence and labels. reports/reconciliation.json records yearly joins, completed game lines and dropback checks. The website reads only src/data/coverage.json. Retrieval time indicates the newest successful asset fetch in each group, separate from inventory time.

## Safe time alignment

Use season, week, game_id, play_id, kickoff date/time and provider timestamps at their appropriate grain. Store actual observation times for future runs. Use strict pre-kickoff as-of joins, lag past game aggregates and exclude final results, same-game EPA, season summaries and later revisions. A historical download does not establish what was known before a game. Lines lack quote timestamps. Historical injuries may be revised. Keep depth chart dt and snapshot_utc. Do not infer early availability from a week label. Postseason participation cannot support within-season 2023+ features until published.

coverage_YEAR.parquet is a join diagnostic, not a projection. Join only unique game/play IDs. coverage_epa holds observed EPA for plays with teams and coverage and remains null otherwise. EPA is expressed from the offensive perspective. Group by defteam_std for EPA allowed. Filter eligible football plays consistently and examine source changes before comparing seasons.

## Sources

[FTN Data via nflverse](https://nflreadr.nflverse.com/reference/load_ftn_charting.html) supplies charting. [Participation](https://nflreadr.nflverse.com/reference/load_participation.html) credits NFL NextGenStats via nflverse through 2022 and FTN Data via nflverse thereafter. These sources specify [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Transformations include filtering, normalization, flags, joins and aggregation. Snap counts originate with Pro Football Reference. Review source-specific terms before redistributing any files. See [publisher schedules](https://nflreadr.nflverse.com/articles/nflverse_data_schedule.html) for expected timing.
