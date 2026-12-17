from pathlib import Path
import os, json, duckdb
from datetime import datetime, timezone

ROOT=Path(__file__).resolve().parents[1]
os.chdir(ROOT)
STORE=ROOT/'store'
for directory in ['research','labels','production','market','audit']:
    (STORE/directory).mkdir(exist_ok=True,parents=True)
db=duckdb.connect('store/'+os.environ.get('FIELDIQ_STAGE','build')+'.duckdb')
q=db.execute
q("set threads=4; set memory_limit='2800MB'; set preserve_insertion_order=false; set timezone='UTC'; set enable_progress_bar=false")
imports=json.loads(Path('reports/imports.json').read_text())
stamp=max(i['retrieved'] for i in imports)
def source(prefix):
    files=['processed/'+i['file'] for i in imports if i['file'].startswith(prefix)]
    return f"read_parquet({files},union_by_name=true)"
def table(name,sql):
    q('create or replace table '+name+' as '+sql)
    print(name,q('select count(*) from '+name).fetchone()[0],flush=True)
def save(name,query=None,group='research'):
    sql=query or 'select * from '+name
    file=f'store/{group}/{name}.parquet'
    n=q(f"copy ({sql}) to '{file}' (format parquet, compression zstd)").fetchone()[0]
    print(file,n,flush=True)
def check(sql):
    if q(sql).fetchone()[0]:
        raise ValueError(sql)
def setup():
    if any(i.get('error') for i in imports):
        raise ValueError('Resolve failed imports before building features')
    for item in imports:
        if item['dataset']=='pbp_participation':
            year=int(item['file'][-12:-8])
            if year>=2023 and datetime.fromisoformat(item['retrieved']).year<=year:
                raise ValueError('Unexpected early participation release. Confirm publication before use.')
    table('rawplay',f"""select game_id, play_id,posteam_std as off, defteam_std as def,
    try_cast(time_of_day as timestamptz) ts, game_seconds_remaining clock_sec,
    qtr,down,ydstogo,play_type, play_deleted, two_point_attempt,qb_spike,qb_kneel,
    qb_dropback=1 dbk, rush_attempt=1 rush, pass_attempt=1 and sack=0 attempt,
    fixed_drive as drive, yardline_100<=20 rz, yards_gained yards, epa, cpoe, air_yards,
    yards_after_catch yac, pass_oe, score_differential,third_down_converted,third_down_failed,
    interception,fumble_lost,sack,pass_touchdown,rush_touchdown,field_goal_result,
    special_teams_play,pass_length,pass_location,run_location,run_gap,shotgun,
    passer_player_id passer,receiver_player_id receiver,rusher_player_id rusher,
    lag(game_seconds_remaining) over w - game_seconds_remaining gap_seconds,
    lag(posteam_std) over w prior_team,lag(qtr) over w prior_qtr
    from {source('play_by_play_')} window w as (partition by game_id order by play_id)""")
    table('games',f"""select game_id,season,week,home_team_std home,away_team_std away,
    home_score,away_score,home_qb_id hqb,away_qb_id aqb, if(first_snap<=first_event,first_snap,null) first_snap, last_snap,
    coalesce(if(first_snap<=first_event,first_snap,null),least(first_event,timezone('America/New_York',try_cast(gameday||' '||gametime as timestamp)))) kickoff
    from {source('games')} left join (select game_id,first(ts order by play_id) filter(play_type='kickoff') first_snap,min(ts) first_event,max(ts) last_snap
    from rawplay group by game_id) using(game_id)""")
    check("select count(*) from games where home_score is not null and (kickoff is null or last_snap<=kickoff)")
    save('cutoffs','select game_id,season,week,kickoff,last_snap,first_snap is not null as observed_kickoff from games','audit')
    table('sides',"""select game_id,season,week,kickoff,last_snap,home team,away opp,true at_home,hqb qb,home_score pts,away_score allowed from games
    union all select game_id,season,week,kickoff,last_snap,away,home,false,aqb,away_score,home_score from games""")
    table('targets',"""select game_id,season,week,team,opp,at_home,kickoff as cutoff,'game' grain from sides where kickoff is not null
    union all select null,w.season,w.week,t.team,null,null,w.cutoff,'week' from
    (select season,week,min(kickoff) cutoff from games group by all having min(kickoff) is not null) w
    cross join (select distinct team from sides) t""")
    table('plays',f"""select r.*,p.defense_coverage_type cov,nullif(p.defense_man_zone_type,'') mz,
      p.offense_personnel op,p.defense_personnel dp,p.offense_formation formation,
      p.was_pressure pressure, f.is_motion motion,f.is_play_action pa,f.is_rpo rpo,
      case when f.n_blitzers between 0 and 11 then f.n_blitzers>0 end blitz,
      case when p.defenders_in_box between 0 and 11 then p.defenders_in_box end box_p,
      case when f.n_defense_box between 0 and 11 then f.n_defense_box end box_f,
      f.qb_location alignment, abs(score_differential)<=7 and qtr<=3 neutral
    from rawplay r left join {source('pbp_participation_')} p using(game_id,play_id)
    left join {source('ftn_charting_')} f using(game_id,play_id)
    where r.play_type in ('pass','run') and r.qb_spike=0 and r.qb_kneel=0 and r.play_deleted=0
    and r.two_point_attempt=0 and r.off is not null and r.def is not null""")
    check('select count(*) from plays p anti join sides s on p.game_id=s.game_id and p.off=s.team and p.def=s.opp')
    save('game_results','select * from sides where pts is not null','labels')
    save('market_features',"select game_id, team, cutoff, null::double spread_line,null::double total_line,null::timestamptz quoted_at from targets where false",'market')
    save('excluded_games',"select game_id,season,week from games where kickoff is null",'audit')

if __name__=='__main__':
    setup()
