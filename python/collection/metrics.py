P = 'Participation'
F = 'FTN'
B = 'Play by play'
G = 'Schedules'
J = 'Joined plays'
CADENCE = {P:'After postseason since 2023; earlier NGS archive', F:'Several times daily in season', B:'After game windows; recheck Thursday', G:'On changes, minutes on game days', J:'After both sources arrive',
'Weekly stats':'After game windows', 'Depth charts':'Daily', 'Injuries':'Daily in season', 'Rosters':'Daily workflow', 'Snaps':'Several times daily in season', 'Player crosswalk':'Unknown'}
NAMES = dict(schedules=G,pbp=B,pbp_participation=P,ftn_charting=F,depth_charts='Depth charts',
             injuries='Injuries',snap_counts='Snaps',rosters='Rosters',stats_player='Weekly stats',players='Player crosswalk')
for kind in ['passing','receiving','rushing']:
    CADENCE['NGS '+kind]='Nightly in season'

FIELDS = {
P:{
'defense_coverage_type':('Coverage family','Charted family, not presnap safety positions. Taxonomy changes in 2023.'),
'defense_man_zone_type':('Man versus zone','Unclassified and blank values are missing.'),
'defense_personnel':('Defensive personnel','Position counts do not identify a front.'),
'offense_personnel':('Offensive personnel','Provider strings, including special teams and unusual packages.'),
'defenders_in_box':('Box count','Count only, no alignment.'),
'offense_formation':('Formation','Vocabulary changes by provider.'),
'number_of_pass_rushers':('Pass rushers','Count is not a blitz flag.'),
'was_pressure':('QB pressure','Charted indicator, not inferred from sacks.'),
'route':('Primary route type','Primary receiver only.'),
'offense_players':('Offensive players on field','On-field IDs do not establish routes.'),
'defense_players':('Defensive players on field','On-field IDs do not establish assignments.'),
'time_to_throw':('Throw time','Timing only.'),
'ngs_air_yards':('NGS air yards','Provider-specific depth.')},
F:{
'qb_location':('QB alignment','U under center, S shotgun, P pistol.'),
'n_defense_box':('FTN box count','Separate provider definition.'),
'is_motion':('Pre-snap motion','No player alignment trajectory.'),
'is_play_action':('Play action','Charted flag.'),
'is_rpo':('Run-pass option','Charted flag.'),
'n_blitzers':('Blitzers','Positive count indicates blitzers.'),
'n_pass_rushers':('FTN pass rushers','Includes non-blitz rushers.'),
'n_offense_backfield':('Backfield size','Count only.')},
B:{
'shotgun':('Shotgun','Zero alone does not prove under center.'),
'pass_location':('Pass location','Left, middle or right.'),
'pass_length':('Pass depth category','Short or deep.'),
'air_yards':('Pass depth','Yards relative to line of scrimmage.'),
'run_location':('Run direction','Does not establish blocking concept.'),
'run_gap':('Run gap','Does not establish blocking concept.'),
'epa':('Play EPA','Post-play result, never a same-play input.')},
G:{
'spread_line':('Historical spread','Home favorite positive. No point-in-time quote history.'),
'total_line':('Historical total','No line movement or guaranteed quote time.'),
'result':('Game result','Includes scheduled games without results.')},
J:{'coverage_epa':('Offense and defense EPA by coverage','Eligibility only: unique game/play match, labeled coverage, both teams and EPA. Group by posteam or defteam. No efficiency estimate fitted.')}
}
ABSENT = {
'Middle field open / closed':'No direct safety shell. Coverage family cannot verify rotation or presnap structure.',
'Defensive front':'No front or technique label. Box counts are distinct.',
'Run concept':'No verified gap, zone or blocking-scheme tag.',
'Receiver alignment':'No per-snap slot, wide or split coordinates.',
'Route participation':'No complete per-receiver routes-run indicator.',
'All receiver route types':'Primary route only.'}
