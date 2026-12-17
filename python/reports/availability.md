# FieldIQ availability audit

Generated 2026-12-17T22:32:09+00:00. Scope starts in 2016. Current season is partial. All percentages use every imported row of that source and season, including inapplicable plays. Nulls, NaNs, empty strings and explicit unknown markers are missing. A missing file has no denominator. A zero flag is observed. Key completeness is the share with every candidate key component present, not league completeness. See profiles.json for all column types, missing counts and key definitions.

[nflverse releases](https://github.com/nflverse/nflverse-data/releases) · [Publisher cadence](https://nflreadr.nflverse.com/articles/nflverse_data_schedule.html) · [Participation dictionary](https://nflreadr.nflverse.com/articles/dictionary_participation.html) · [FTN dictionary](https://nflreadr.nflverse.com/articles/dictionary_ftn_charting.html)

## Dataset coverage

Source | Seasons | Rows | Complete keys % | Excess keys | Retrieved UTC | Expected cadence
---|---|---:|---:|---:|---|---
Depth charts | 2016–2026 | 1804581 | 98.865 | 6043 | 2026-12-17T22:27:17+00:00 | Daily
FTN | 2022–2026 | 220385 | 100.0 | 0 | 2026-12-17T22:26:31+00:00 | Several times daily in season
Injuries | 2016–2026 | 60345 | 100.0 | 2 | 2026-12-17T22:26:57+00:00 | Daily in season
NGS passing | 2016–2026 | 6387 | 99.875 | 0 | 2026-12-17T22:26:37+00:00 | Nightly in season
NGS receiving | 2016–2026 | 15802 | 99.905 | 0 | 2026-12-17T22:26:38+00:00 | Nightly in season
NGS rushing | 2016–2026 | 6525 | 99.893 | 0 | 2026-12-17T22:26:38+00:00 | Nightly in season
Participation | 2016–2025 | 478989 | 100.0 | 0 | 2026-12-17T22:26:24+00:00 | After postseason since 2023; earlier NGS archive
Play by play | 2016–2026 | 520482 | 100.0 | 0 | 2026-12-17T22:28:36+00:00 | After game windows; recheck Thursday
Player crosswalk | Reference | 26513 | 100.0 | 0 | 2026-12-17T22:28:36+00:00 | Unknown
Rosters | 2016–2026 | 34108 | 99.962 | 0 | 2026-12-17T22:27:50+00:00 | Daily workflow
Schedules | 2016–2026 | 3033 | 100.0 | 0 | 2026-12-17T22:26:09+00:00 | On changes, minutes on game days
Snaps | 2016–2026 | 272523 | 100.0 | 0 | 2026-12-17T22:27:30+00:00 | Several times daily in season
Weekly stats | 2016–2026 | 196445 | 100.0 | 0 | 2026-12-17T22:28:11+00:00 | After game windows

## Review flags

Counts outside 0–11 are flagged, retained and counted as present. Repeat keys are excess rows among complete keys. Exact repeats include rows with incomplete keys. Do not add the two counts.

Dataset | Year | Check | Rows
---|---|---|---:
Participation | 2024 | number_of_pass_rushers_out_of_range | 1
Participation | 2023 | number_of_pass_rushers_out_of_range | 1
FTN | 2022 | n_defense_box_out_of_range | 1
FTN | 2023 | n_pass_rushers_out_of_range | 1
FTN | 2024 | n_pass_rushers_out_of_range | 1
FTN | 2026 | n_blitzers_out_of_range | 2
FTN | 2026 | n_pass_rushers_out_of_range | 2
Depth charts | 2016 | Exact duplicate rows beyond first | 53
Depth charts | 2017 | Exact duplicate rows beyond first | 102
Depth charts | 2018 | Exact duplicate rows beyond first | 123
Depth charts | 2019 | Exact duplicate rows beyond first | 170
Depth charts | 2020 | Exact duplicate rows beyond first | 85
Depth charts | 2021 | Exact duplicate rows beyond first | 145
Depth charts | 2022 | Exact duplicate rows beyond first | 171
Depth charts | 2023 | Exact duplicate rows beyond first | 182
Depth charts | 2024 | Exact duplicate rows beyond first | 207

## Observed variables

Metric | Source | Column | Populated seasons | Missing % | Cadence | Interpretation
---|---|---|---|---:|---|---
Coverage family | Participation | defense_coverage_type | 2018–2025 | 66.226 | After postseason since 2023; earlier NGS archive | Charted family, not presnap safety positions. Taxonomy changes in 2023.
Man versus zone | Participation | defense_man_zone_type | 2018–2025 | 66.226 | After postseason since 2023; earlier NGS archive | Unclassified and blank values are missing.
Defensive personnel | Participation | defense_personnel | 2016–2025 | 17.214 | After postseason since 2023; earlier NGS archive | Position counts do not identify a front.
Offensive personnel | Participation | offense_personnel | 2016–2025 | 17.214 | After postseason since 2023; earlier NGS archive | Provider strings, including special teams and unusual packages.
Box count | Participation | defenders_in_box | 2016–2025 | 18.508 | After postseason since 2023; earlier NGS archive | Count only, no alignment.
Formation | Participation | offense_formation | 2016–2025 | 25.199 | After postseason since 2023; earlier NGS archive | Vocabulary changes by provider.
Pass rushers | Participation | number_of_pass_rushers | 2016–2025 | 41.168 | After postseason since 2023; earlier NGS archive | Count is not a blitz flag.
QB pressure | Participation | was_pressure | 2016–2025 | 43.854 | After postseason since 2023; earlier NGS archive | Charted indicator, not inferred from sacks.
Primary route type | Participation | route | 2016–2025 | 61.304 | After postseason since 2023; earlier NGS archive | Primary receiver only.
Offensive players on field | Participation | offense_players | 2016–2025 | 6.093 | After postseason since 2023; earlier NGS archive | On-field IDs do not establish routes.
Defensive players on field | Participation | defense_players | 2016–2025 | 6.091 | After postseason since 2023; earlier NGS archive | On-field IDs do not establish assignments.
Throw time | Participation | time_to_throw | 2016–2025 | 60.1 | After postseason since 2023; earlier NGS archive | Timing only.
NGS air yards | Participation | ngs_air_yards | 2016–2022 | 73.067 | After postseason since 2023; earlier NGS archive | Provider-specific depth.
QB alignment | FTN | qb_location | 2022–2026 | 21.542 | Several times daily in season | U under center, S shotgun, P pistol.
FTN box count | FTN | n_defense_box | 2022–2026 | 0.0 | Several times daily in season | Separate provider definition.
Pre-snap motion | FTN | is_motion | 2022–2026 | 0.0 | Several times daily in season | No player alignment trajectory.
Play action | FTN | is_play_action | 2022–2026 | 0.0 | Several times daily in season | Charted flag.
Run-pass option | FTN | is_rpo | 2022–2026 | 0.0 | Several times daily in season | Charted flag.
Blitzers | FTN | n_blitzers | 2022–2026 | 0.0 | Several times daily in season | Positive count indicates blitzers.
FTN pass rushers | FTN | n_pass_rushers | 2022–2026 | 0.644 | Several times daily in season | Includes non-blitz rushers.
Backfield size | FTN | n_offense_backfield | 2022–2026 | 1.64 | Several times daily in season | Count only.
Shotgun | Play by play | shotgun | 2016–2026 | 0.0 | After game windows; recheck Thursday | Zero alone does not prove under center.
Pass location | Play by play | pass_location | 2016–2026 | 61.372 | After game windows; recheck Thursday | Left, middle or right.
Pass depth category | Play by play | pass_length | 2016–2026 | 61.372 | After game windows; recheck Thursday | Short or deep.
Pass depth | Play by play | air_yards | 2016–2026 | 61.217 | After game windows; recheck Thursday | Yards relative to line of scrimmage.
Run direction | Play by play | run_location | 2016–2026 | 70.686 | After game windows; recheck Thursday | Does not establish blocking concept.
Run gap | Play by play | run_gap | 2016–2026 | 78.655 | After game windows; recheck Thursday | Does not establish blocking concept.
Play EPA | Play by play | epa | 2016–2026 | 1.147 | After game windows; recheck Thursday | Post-play result, never a same-play input.
Historical spread | Schedules | spread_line | 2016–2026 | 1.055 | On changes, minutes on game days | Home favorite positive. No point-in-time quote history.
Historical total | Schedules | total_line | 2016–2026 | 1.055 | On changes, minutes on game days | No line movement or guaranteed quote time.
Game result | Schedules | result | 2016–2026 | 2.11 | On changes, minutes on game days | Includes scheduled games without results.
Offense and defense EPA by coverage | Joined plays | coverage_epa | 2018–2025 | 68.919 | After both sources arrive | Eligibility only: unique game/play match, labeled coverage, both teams and EPA. Group by posteam or defteam. No efficiency estimate fitted.

## Coverage labels

Each label shares the missing percentage of its parent field. Other observed labels are not missing. Counts are charted rows, not coverage rates.

Label | Field | Seasons | Count
---|---|---|---:
2_MAN | defense_coverage_type | 2018–2025 | 6134
BLOWN | defense_coverage_type | 2023–2025 | 101
COMBO | defense_coverage_type | 2023–2025 | 1746
COVER_0 | defense_coverage_type | 2018–2025 | 6866
COVER_1 | defense_coverage_type | 2018–2025 | 45902
COVER_2 | defense_coverage_type | 2018–2025 | 25747
COVER_3 | defense_coverage_type | 2018–2025 | 44096
COVER_4 | defense_coverage_type | 2018–2025 | 19202
COVER_6 | defense_coverage_type | 2018–2025 | 10196
COVER_9 | defense_coverage_type | 2023–2025 | 1354
PREVENT | defense_coverage_type | 2018–2022 | 431
MAN_COVERAGE | defense_man_zone_type | 2018–2025 | 58902
ZONE_COVERAGE | defense_man_zone_type | 2018–2025 | 102873
ANGLE | route | 2016–2022 | 5025
CORNER | route | 2016–2025 | 6699
CROSS | route | 2016–2022 | 15154
DEEP OUT | route | 2023–2025 | 4166
FLAT | route | 2016–2022 | 17933
GO | route | 2016–2025 | 21106
HITCH | route | 2016–2022 | 20512
HITCH/CURL | route | 2023–2025 | 9913
IN | route | 2016–2022 | 6268
IN/DIG | route | 2023–2025 | 5232
OUT | route | 2016–2022 | 15346
POST | route | 2016–2025 | 9242
QUICK OUT | route | 2023–2025 | 10722
SCREEN | route | 2016–2025 | 17067
SHALLOW CROSS/DRAG | route | 2023–2025 | 3873
SLANT | route | 2016–2025 | 12505
SWING | route | 2023–2025 | 2638
TEXAS/ANGLE | route | 2023–2025 | 570
WHEEL | route | 2016–2025 | 1378
EMPTY | offense_formation | 2016–2022 | 21234
I_FORM | offense_formation | 2016–2022 | 21689
JUMBO | offense_formation | 2016–2022 | 2626
PISTOL | offense_formation | 2016–2025 | 13900
SHOTGUN | offense_formation | 2016–2025 | 203496
SINGLEBACK | offense_formation | 2016–2022 | 61713
UNDER CENTER | offense_formation | 2023–2025 | 32613
WILDCAT | offense_formation | 2016–2022 | 1017

## Unavailable direct measures

No verified column or seasons. Missing rate and update frequency are undefined.

- **Middle field open / closed** — No direct safety shell. Coverage family cannot verify rotation or presnap structure.
- **Defensive front** — No front or technique label. Box counts are distinct.
- **Run concept** — No verified gap, zone or blocking-scheme tag.
- **Receiver alignment** — No per-snap slot, wide or split coordinates.
- **Route participation** — No complete per-receiver routes-run indicator.
- **All receiver route types** — Primary route only.

## Processing issues

No failed files. See duplicate and missing-key diagnostics above.

## By season

Metric | Source | Year | Rows | Missing | Missing %
---|---|---|---:|---:|---:
Coverage family | Participation | 2016 | 48434 | 48434 | 100.0
Coverage family | Participation | 2017 | 47998 | 47998 | 100.0
Coverage family | Participation | 2018 | 47875 | 29481 | 61.579
Coverage family | Participation | 2019 | 48034 | 29544 | 61.506
Coverage family | Participation | 2020 | 48513 | 29586 | 60.986
Coverage family | Participation | 2021 | 50714 | 31104 | 61.332
Coverage family | Participation | 2022 | 50150 | 31175 | 62.164
Coverage family | Participation | 2023 | 46168 | 23252 | 50.364
Coverage family | Participation | 2024 | 45919 | 23511 | 51.201
Coverage family | Participation | 2025 | 45184 | 23129 | 51.188
Man versus zone | Participation | 2016 | 48434 | 48434 | 100.0
Man versus zone | Participation | 2017 | 47998 | 47998 | 100.0
Man versus zone | Participation | 2018 | 47875 | 29481 | 61.579
Man versus zone | Participation | 2019 | 48034 | 29544 | 61.506
Man versus zone | Participation | 2020 | 48513 | 29586 | 60.986
Man versus zone | Participation | 2021 | 50714 | 31104 | 61.332
Man versus zone | Participation | 2022 | 50150 | 31175 | 62.164
Man versus zone | Participation | 2023 | 46168 | 23252 | 50.364
Man versus zone | Participation | 2024 | 45919 | 23511 | 51.201
Man versus zone | Participation | 2025 | 45184 | 23129 | 51.188
Defensive personnel | Participation | 2016 | 48434 | 11898 | 24.565
Defensive personnel | Participation | 2017 | 47998 | 11860 | 24.709
Defensive personnel | Participation | 2018 | 47875 | 11658 | 24.351
Defensive personnel | Participation | 2019 | 48034 | 11478 | 23.896
Defensive personnel | Participation | 2020 | 48513 | 11589 | 23.888
Defensive personnel | Participation | 2021 | 50714 | 12050 | 23.761
Defensive personnel | Participation | 2022 | 50150 | 11922 | 23.773
Defensive personnel | Participation | 2023 | 46168 | 0 | 0.0
Defensive personnel | Participation | 2024 | 45919 | 0 | 0.0
Defensive personnel | Participation | 2025 | 45184 | 0 | 0.0
Offensive personnel | Participation | 2016 | 48434 | 11898 | 24.565
Offensive personnel | Participation | 2017 | 47998 | 11860 | 24.709
Offensive personnel | Participation | 2018 | 47875 | 11658 | 24.351
Offensive personnel | Participation | 2019 | 48034 | 11478 | 23.896
Offensive personnel | Participation | 2020 | 48513 | 11589 | 23.888
Offensive personnel | Participation | 2021 | 50714 | 12050 | 23.761
Offensive personnel | Participation | 2022 | 50150 | 11922 | 23.773
Offensive personnel | Participation | 2023 | 46168 | 0 | 0.0
Offensive personnel | Participation | 2024 | 45919 | 0 | 0.0
Offensive personnel | Participation | 2025 | 45184 | 0 | 0.0
Box count | Participation | 2016 | 48434 | 12751 | 26.327
Box count | Participation | 2017 | 47998 | 12593 | 26.237
Box count | Participation | 2018 | 47875 | 12619 | 26.358
Box count | Participation | 2019 | 48034 | 12398 | 25.811
Box count | Participation | 2020 | 48513 | 12433 | 25.628
Box count | Participation | 2021 | 50714 | 12982 | 25.598
Box count | Participation | 2022 | 50150 | 12850 | 25.623
Box count | Participation | 2023 | 46168 | 0 | 0.0
Box count | Participation | 2024 | 45919 | 14 | 0.03
Box count | Participation | 2025 | 45184 | 9 | 0.02
Formation | Participation | 2016 | 48434 | 13434 | 27.737
Formation | Participation | 2017 | 47998 | 13310 | 27.73
Formation | Participation | 2018 | 47875 | 13381 | 27.95
Formation | Participation | 2019 | 48034 | 12902 | 26.86
Formation | Participation | 2020 | 48513 | 13069 | 26.939
Formation | Participation | 2021 | 50714 | 13693 | 27.0
Formation | Participation | 2022 | 50150 | 13358 | 26.636
Formation | Participation | 2023 | 46168 | 9209 | 19.947
Formation | Participation | 2024 | 45919 | 9237 | 20.116
Formation | Participation | 2025 | 45184 | 9108 | 20.158
Pass rushers | Participation | 2016 | 48434 | 28154 | 58.129
Pass rushers | Participation | 2017 | 47998 | 28423 | 59.217
Pass rushers | Participation | 2018 | 47875 | 27194 | 56.802
Pass rushers | Participation | 2019 | 48034 | 27234 | 56.697
Pass rushers | Participation | 2020 | 48513 | 27386 | 56.451
Pass rushers | Participation | 2021 | 50714 | 28738 | 56.667
Pass rushers | Participation | 2022 | 50150 | 28742 | 57.312
Pass rushers | Participation | 2023 | 46168 | 1294 | 2.803
Pass rushers | Participation | 2024 | 45919 | 14 | 0.03
Pass rushers | Participation | 2025 | 45184 | 9 | 0.02
QB pressure | Participation | 2016 | 48434 | 29327 | 60.55
QB pressure | Participation | 2017 | 47998 | 29722 | 61.923
QB pressure | Participation | 2018 | 47875 | 29468 | 61.552
QB pressure | Participation | 2019 | 48034 | 29561 | 61.542
QB pressure | Participation | 2020 | 48513 | 29616 | 61.048
QB pressure | Participation | 2021 | 50714 | 31131 | 61.385
QB pressure | Participation | 2022 | 50150 | 31207 | 62.227
QB pressure | Participation | 2023 | 46168 | 0 | 0.0
QB pressure | Participation | 2024 | 45919 | 14 | 0.03
QB pressure | Participation | 2025 | 45184 | 9 | 0.02
Primary route type | Participation | 2016 | 48434 | 29667 | 61.252
Primary route type | Participation | 2017 | 47998 | 30038 | 62.582
Primary route type | Participation | 2018 | 47875 | 29949 | 62.557
Primary route type | Participation | 2019 | 48034 | 30262 | 63.001
Primary route type | Participation | 2020 | 48513 | 30299 | 62.455
Primary route type | Participation | 2021 | 50714 | 31777 | 62.659
Primary route type | Participation | 2022 | 50150 | 31974 | 63.757
Primary route type | Participation | 2023 | 46168 | 26552 | 57.512
Primary route type | Participation | 2024 | 45919 | 26809 | 58.383
Primary route type | Participation | 2025 | 45184 | 26313 | 58.235
Offensive players on field | Participation | 2016 | 48434 | 4093 | 8.451
Offensive players on field | Participation | 2017 | 47998 | 4048 | 8.434
Offensive players on field | Participation | 2018 | 47875 | 4153 | 8.675
Offensive players on field | Participation | 2019 | 48034 | 4058 | 8.448
Offensive players on field | Participation | 2020 | 48513 | 4152 | 8.559
Offensive players on field | Participation | 2021 | 50714 | 4388 | 8.652
Offensive players on field | Participation | 2022 | 50150 | 4292 | 8.558
Offensive players on field | Participation | 2023 | 46168 | 0 | 0.0
Offensive players on field | Participation | 2024 | 45919 | 0 | 0.0
Offensive players on field | Participation | 2025 | 45184 | 0 | 0.0
Defensive players on field | Participation | 2016 | 48434 | 4089 | 8.442
Defensive players on field | Participation | 2017 | 47998 | 4048 | 8.434
Defensive players on field | Participation | 2018 | 47875 | 4153 | 8.675
Defensive players on field | Participation | 2019 | 48034 | 4058 | 8.448
Defensive players on field | Participation | 2020 | 48513 | 4151 | 8.556
Defensive players on field | Participation | 2021 | 50714 | 4386 | 8.648
Defensive players on field | Participation | 2022 | 50150 | 4291 | 8.556
Defensive players on field | Participation | 2023 | 46168 | 0 | 0.0
Defensive players on field | Participation | 2024 | 45919 | 0 | 0.0
Defensive players on field | Participation | 2025 | 45184 | 0 | 0.0
Throw time | Participation | 2016 | 48434 | 29323 | 60.542
Throw time | Participation | 2017 | 47998 | 29718 | 61.915
Throw time | Participation | 2018 | 47875 | 29467 | 61.55
Throw time | Participation | 2019 | 48034 | 29556 | 61.531
Throw time | Participation | 2020 | 48513 | 29616 | 61.048
Throw time | Participation | 2021 | 50714 | 31131 | 61.385
Throw time | Participation | 2022 | 50150 | 31207 | 62.227
Throw time | Participation | 2023 | 46168 | 25862 | 56.017
Throw time | Participation | 2024 | 45919 | 26186 | 57.027
Throw time | Participation | 2025 | 45184 | 25806 | 57.113
NGS air yards | Participation | 2016 | 48434 | 29343 | 60.583
NGS air yards | Participation | 2017 | 47998 | 29724 | 61.928
NGS air yards | Participation | 2018 | 47875 | 29500 | 61.619
NGS air yards | Participation | 2019 | 48034 | 30204 | 62.88
NGS air yards | Participation | 2020 | 48513 | 30259 | 62.373
NGS air yards | Participation | 2021 | 50714 | 31738 | 62.582
NGS air yards | Participation | 2022 | 50150 | 31942 | 63.693
NGS air yards | Participation | 2023 | 46168 | 46168 | 100.0
NGS air yards | Participation | 2024 | 45919 | 45919 | 100.0
NGS air yards | Participation | 2025 | 45184 | 45184 | 100.0
QB alignment | FTN | 2022 | 41643 | 4870 | 11.695
QB alignment | FTN | 2023 | 48225 | 11265 | 23.359
QB alignment | FTN | 2024 | 48031 | 11605 | 24.161
QB alignment | FTN | 2025 | 47316 | 11241 | 23.757
QB alignment | FTN | 2026 | 35170 | 8495 | 24.154
FTN box count | FTN | 2022 | 41643 | 0 | 0.0
FTN box count | FTN | 2023 | 48225 | 0 | 0.0
FTN box count | FTN | 2024 | 48031 | 0 | 0.0
FTN box count | FTN | 2025 | 47316 | 0 | 0.0
FTN box count | FTN | 2026 | 35170 | 0 | 0.0
Pre-snap motion | FTN | 2022 | 41643 | 0 | 0.0
Pre-snap motion | FTN | 2023 | 48225 | 0 | 0.0
Pre-snap motion | FTN | 2024 | 48031 | 0 | 0.0
Pre-snap motion | FTN | 2025 | 47316 | 0 | 0.0
Pre-snap motion | FTN | 2026 | 35170 | 0 | 0.0
Play action | FTN | 2022 | 41643 | 0 | 0.0
Play action | FTN | 2023 | 48225 | 0 | 0.0
Play action | FTN | 2024 | 48031 | 0 | 0.0
Play action | FTN | 2025 | 47316 | 0 | 0.0
Play action | FTN | 2026 | 35170 | 0 | 0.0
Run-pass option | FTN | 2022 | 41643 | 0 | 0.0
Run-pass option | FTN | 2023 | 48225 | 0 | 0.0
Run-pass option | FTN | 2024 | 48031 | 0 | 0.0
Run-pass option | FTN | 2025 | 47316 | 0 | 0.0
Run-pass option | FTN | 2026 | 35170 | 0 | 0.0
Blitzers | FTN | 2022 | 41643 | 0 | 0.0
Blitzers | FTN | 2023 | 48225 | 0 | 0.0
Blitzers | FTN | 2024 | 48031 | 0 | 0.0
Blitzers | FTN | 2025 | 47316 | 0 | 0.0
Blitzers | FTN | 2026 | 35170 | 0 | 0.0
FTN pass rushers | FTN | 2022 | 41643 | 0 | 0.0
FTN pass rushers | FTN | 2023 | 48225 | 1419 | 2.942
FTN pass rushers | FTN | 2024 | 48031 | 0 | 0.0
FTN pass rushers | FTN | 2025 | 47316 | 0 | 0.0
FTN pass rushers | FTN | 2026 | 35170 | 0 | 0.0
Backfield size | FTN | 2022 | 41643 | 0 | 0.0
Backfield size | FTN | 2023 | 48225 | 2840 | 5.889
Backfield size | FTN | 2024 | 48031 | 0 | 0.0
Backfield size | FTN | 2025 | 47316 | 774 | 1.636
Backfield size | FTN | 2026 | 35170 | 0 | 0.0
Shotgun | Play by play | 2016 | 47651 | 0 | 0.0
Shotgun | Play by play | 2017 | 47245 | 0 | 0.0
Shotgun | Play by play | 2018 | 47109 | 0 | 0.0
Shotgun | Play by play | 2019 | 47260 | 0 | 0.0
Shotgun | Play by play | 2020 | 47705 | 0 | 0.0
Shotgun | Play by play | 2021 | 49922 | 0 | 0.0
Shotgun | Play by play | 2022 | 49434 | 0 | 0.0
Shotgun | Play by play | 2023 | 49665 | 0 | 0.0
Shotgun | Play by play | 2024 | 49492 | 0 | 0.0
Shotgun | Play by play | 2025 | 48771 | 0 | 0.0
Shotgun | Play by play | 2026 | 36228 | 0 | 0.0
Pass location | Play by play | 2016 | 47651 | 28633 | 60.089
Pass location | Play by play | 2017 | 47245 | 28972 | 61.323
Pass location | Play by play | 2018 | 47109 | 28704 | 60.931
Pass location | Play by play | 2019 | 47260 | 28783 | 60.904
Pass location | Play by play | 2020 | 47705 | 28816 | 60.405
Pass location | Play by play | 2021 | 49922 | 30343 | 60.781
Pass location | Play by play | 2022 | 49434 | 30493 | 61.684
Pass location | Play by play | 2023 | 49665 | 30481 | 61.373
Pass location | Play by play | 2024 | 49492 | 30987 | 62.61
Pass location | Play by play | 2025 | 48771 | 30483 | 62.502
Pass location | Play by play | 2026 | 36228 | 22733 | 62.75
Pass depth category | Play by play | 2016 | 47651 | 28633 | 60.089
Pass depth category | Play by play | 2017 | 47245 | 28972 | 61.323
Pass depth category | Play by play | 2018 | 47109 | 28704 | 60.931
Pass depth category | Play by play | 2019 | 47260 | 28783 | 60.904
Pass depth category | Play by play | 2020 | 47705 | 28816 | 60.405
Pass depth category | Play by play | 2021 | 49922 | 30343 | 60.781
Pass depth category | Play by play | 2022 | 49434 | 30493 | 61.684
Pass depth category | Play by play | 2023 | 49665 | 30481 | 61.373
Pass depth category | Play by play | 2024 | 49492 | 30987 | 62.61
Pass depth category | Play by play | 2025 | 48771 | 30483 | 62.502
Pass depth category | Play by play | 2026 | 36228 | 22733 | 62.75
Pass depth | Play by play | 2016 | 47651 | 28540 | 59.894
Pass depth | Play by play | 2017 | 47245 | 28915 | 61.202
Pass depth | Play by play | 2018 | 47109 | 28623 | 60.759
Pass depth | Play by play | 2019 | 47260 | 28705 | 60.738
Pass depth | Play by play | 2020 | 47705 | 28738 | 60.241
Pass depth | Play by play | 2021 | 49922 | 30282 | 60.659
Pass depth | Play by play | 2022 | 49434 | 30436 | 61.569
Pass depth | Play by play | 2023 | 49665 | 30415 | 61.24
Pass depth | Play by play | 2024 | 49492 | 30912 | 62.459
Pass depth | Play by play | 2025 | 48771 | 30402 | 62.336
Pass depth | Play by play | 2026 | 36228 | 22657 | 62.54
Run direction | Play by play | 2016 | 47651 | 34292 | 71.965
Run direction | Play by play | 2017 | 47245 | 33456 | 70.814
Run direction | Play by play | 2018 | 47109 | 33773 | 71.691
Run direction | Play by play | 2019 | 47260 | 33790 | 71.498
Run direction | Play by play | 2020 | 47705 | 33791 | 70.833
Run direction | Play by play | 2021 | 49922 | 35321 | 70.752
Run direction | Play by play | 2022 | 49434 | 34553 | 69.897
Run direction | Play by play | 2023 | 49665 | 34942 | 70.355
Run direction | Play by play | 2024 | 49492 | 34612 | 69.935
Run direction | Play by play | 2025 | 48771 | 34004 | 69.722
Run direction | Play by play | 2026 | 36228 | 25374 | 70.04
Run gap | Play by play | 2016 | 47651 | 38101 | 79.958
Run gap | Play by play | 2017 | 47245 | 37350 | 79.056
Run gap | Play by play | 2018 | 47109 | 37796 | 80.231
Run gap | Play by play | 2019 | 47260 | 37468 | 79.281
Run gap | Play by play | 2020 | 47705 | 37404 | 78.407
Run gap | Play by play | 2021 | 49922 | 39247 | 78.617
Run gap | Play by play | 2022 | 49434 | 38278 | 77.433
Run gap | Play by play | 2023 | 49665 | 38849 | 78.222
Run gap | Play by play | 2024 | 49492 | 38354 | 77.495
Run gap | Play by play | 2025 | 48771 | 37913 | 77.737
Run gap | Play by play | 2026 | 36228 | 28624 | 79.011
Play EPA | Play by play | 2016 | 47651 | 542 | 1.137
Play EPA | Play by play | 2017 | 47245 | 539 | 1.141
Play EPA | Play by play | 2018 | 47109 | 542 | 1.151
Play EPA | Play by play | 2019 | 47260 | 545 | 1.153
Play EPA | Play by play | 2020 | 47705 | 538 | 1.128
Play EPA | Play by play | 2021 | 49922 | 570 | 1.142
Play EPA | Play by play | 2022 | 49434 | 568 | 1.149
Play EPA | Play by play | 2023 | 49665 | 570 | 1.148
Play EPA | Play by play | 2024 | 49492 | 570 | 1.152
Play EPA | Play by play | 2025 | 48771 | 570 | 1.169
Play EPA | Play by play | 2026 | 36228 | 416 | 1.148
Historical spread | Schedules | 2016 | 267 | 0 | 0.0
Historical spread | Schedules | 2017 | 267 | 0 | 0.0
Historical spread | Schedules | 2018 | 267 | 0 | 0.0
Historical spread | Schedules | 2019 | 267 | 0 | 0.0
Historical spread | Schedules | 2020 | 269 | 0 | 0.0
Historical spread | Schedules | 2021 | 285 | 0 | 0.0
Historical spread | Schedules | 2022 | 284 | 0 | 0.0
Historical spread | Schedules | 2023 | 285 | 0 | 0.0
Historical spread | Schedules | 2024 | 285 | 0 | 0.0
Historical spread | Schedules | 2025 | 285 | 0 | 0.0
Historical spread | Schedules | 2026 | 272 | 32 | 11.765
Historical total | Schedules | 2016 | 267 | 0 | 0.0
Historical total | Schedules | 2017 | 267 | 0 | 0.0
Historical total | Schedules | 2018 | 267 | 0 | 0.0
Historical total | Schedules | 2019 | 267 | 0 | 0.0
Historical total | Schedules | 2020 | 269 | 0 | 0.0
Historical total | Schedules | 2021 | 285 | 0 | 0.0
Historical total | Schedules | 2022 | 284 | 0 | 0.0
Historical total | Schedules | 2023 | 285 | 0 | 0.0
Historical total | Schedules | 2024 | 285 | 0 | 0.0
Historical total | Schedules | 2025 | 285 | 0 | 0.0
Historical total | Schedules | 2026 | 272 | 32 | 11.765
Game result | Schedules | 2016 | 267 | 0 | 0.0
Game result | Schedules | 2017 | 267 | 0 | 0.0
Game result | Schedules | 2018 | 267 | 0 | 0.0
Game result | Schedules | 2019 | 267 | 0 | 0.0
Game result | Schedules | 2020 | 269 | 0 | 0.0
Game result | Schedules | 2021 | 285 | 0 | 0.0
Game result | Schedules | 2022 | 284 | 0 | 0.0
Game result | Schedules | 2023 | 285 | 0 | 0.0
Game result | Schedules | 2024 | 285 | 0 | 0.0
Game result | Schedules | 2025 | 285 | 0 | 0.0
Game result | Schedules | 2026 | 272 | 64 | 23.529
Offense and defense EPA by coverage | Joined plays | 2016 | 47651 | 47651 | 100.0
Offense and defense EPA by coverage | Joined plays | 2017 | 47245 | 47245 | 100.0
Offense and defense EPA by coverage | Joined plays | 2018 | 47109 | 28716 | 60.957
Offense and defense EPA by coverage | Joined plays | 2019 | 47260 | 28771 | 60.878
Offense and defense EPA by coverage | Joined plays | 2020 | 47705 | 28778 | 60.325
Offense and defense EPA by coverage | Joined plays | 2021 | 49922 | 30312 | 60.719
Offense and defense EPA by coverage | Joined plays | 2022 | 49434 | 30459 | 61.615
Offense and defense EPA by coverage | Joined plays | 2023 | 49665 | 26749 | 53.859
Offense and defense EPA by coverage | Joined plays | 2024 | 49492 | 27084 | 54.724
Offense and defense EPA by coverage | Joined plays | 2025 | 48771 | 26716 | 54.778
Offense and defense EPA by coverage | Joined plays | 2026 | 36228 | 36228 | 100.0
