from base import *

# Scalar SQL per observed play. AVG ignores unavailable values, COUNT supplies the denominator.
metrics={
'epa':'epa','pass_epa':'if(dbk,epa,null)','rush_epa':'if(rush,epa,null)',
'success':'epa>0','pass_success':'if(dbk,epa>0,null)','rush_success':'if(rush,epa>0,null)',
'explosive':'yards>=if(play_type=\'pass\',20,10)','early_epa':'if(down in (1,2),epa,null)',
'third_down':'if(down=3 and third_down_converted+third_down_failed=1,third_down_converted,null)',
'red_zone_epa':'if(rz,epa,null)','yards':'yards','pressure':'if(dbk,pressure,null)',
'sack':'if(dbk,sack,null)','turnover':'interception=1 or fumble_lost=1',
'interception':'if(attempt,interception,null)','cpoe':'cpoe','adot':'if(attempt,air_yards,null)',
'yac':'yac','proe':'pass_oe','neutral_pass':'if(neutral,dbk,null)',
'neutral_pace':'if(neutral and prior_team=off and prior_qtr=qtr and gap_seconds between 1 and 45,gap_seconds,null)'}
extra={'points':'final team points per game (all phases)','plays':'eligible scrimmage plays per game',
       'possessions':'distinct non-null fixed drives with an eligible play per game',
       'points_drive':'6 per pass/rush TD plus 3 per made FG on qualifying drives / qualifying drives, excluding tries',
       'special_epa':'mean EPA for undeleted punts, kickoffs, field goals and extra points with possession'}
names=[s+'_'+k for s in ['o','d'] for k in [*metrics,*extra]]
def generate():
    cols=','.join(f'avg(({v})::double) as {k},count({v})::int {k}_n' for k,v in metrics.items())
    table('unit',f"""with drives as (select distinct game_id,off,drive from plays where drive is not null),
      points as (select game_id,off,sum(case when pass_touchdown=1 or rush_touchdown=1 then 6
        when field_goal_result='made' then 3 else 0 end) pts_drive from rawplay join drives using(game_id,off,drive)
        where play_deleted=0 and play_type in ('pass','run','field_goal') and coalesce(two_point_attempt,0)=0 group by all),
      special as (select game_id,off,avg(epa) special_epa,count(epa) special_epa_n from rawplay
        where play_type in ('punt','kickoff','field_goal','extra_point') and play_deleted=0 group by all),
      base as (select game_id,off,count(*) plays,count(distinct drive) possessions,{cols} from plays group by game_id,off)
      select base.*,1 plays_n,1 possessions_n,s.pts as points,1 points_n,
        pts_drive/nullif(possessions,0) points_drive,possessions points_drive_n,special_epa,coalesce(special_epa_n,0) special_epa_n
      from base join sides s on s.game_id=base.game_id and s.team=base.off
      left join points on points.game_id=base.game_id and points.off=base.off
      left join special on special.game_id=base.game_id and special.off=base.off""")
    cols=','.join(f'{s}.{k}{n} as {s}_{k}{n}' for s in ['o','d'] for k in [*metrics,*extra] for n in ('','_n'))
    table('team_obs',f"""select s.* exclude(pts,allowed), {cols} from sides s
      join unit o on s.game_id=o.game_id and s.team=o.off join unit d on s.game_id=d.game_id and s.opp=d.off""")
    check('select abs(count(*)-(select count(*) from sides where pts is not null)) from team_obs')
    save('team_observations',group='labels',query='select * from team_obs')
    table('hist',"""select t.*,h.game_id source_id,h.kickoff start_ts,h.last_snap ended,h.season sy,h.at_home was_home,h.qb,
        row_number() over w rn, first_value(h.qb) over w last_qb from targets t join team_obs h
        on t.team=h.team and h.season between t.season-1 and t.season and h.last_snap<t.cutoff
        window w as (partition by t.game_id,t.grain,t.team,t.season,t.week order by h.kickoff desc)""")
    save('team_lineage','select * from hist','audit')
    roll('team','team_obs','hist',names)

def roll(kind,obs,history,fields):
    keys='t.game_id,t.team,t.season,t.week,t.cutoff,t.grain'
    cond='h.game_id=t.source_id and h.team=t.team'
    if kind=='player':
        keys+=',t.player_key,t.position'
        cond='h.game_id=t.source_id and h.player_key=t.player_key and h.team=t.source_team'
    weights="if(period='ew',pow(0.5,(rn-1)/4.0),1)"
    windows={'season':'sy=t.season','previous':'sy=t.season-1','last8':'rn<=8','last4':'rn<=4','last2':'rn<=2',
             'ew':'true','home':'was_home','away':'not was_home','last_qb':'t.qb=t.last_qb'}
    windows_sql=','.join(f"if({v},'{k}',null)" for k,v in windows.items())
    # Split by season for bounded group state.
    parts=[]
    for year, in q('select distinct season from games order by season').fetchall():
        prefix=f'store/{kind}_partial_{year}.parquet'
        columns=','.join(f"""sum(h.{k}*h.{k}_n*wt)/nullif(sum(h.{k}_n*wt),0) {k},
            sum(h.{k}_n)::int {k}_n""" for k in fields)
        q(f"""copy (select {keys},period, max(ended) latest_source,count(*)::int games,
             first(t.last_qb) as prior_starter, {columns}
             from (select *,{weights} wt from (select *,unnest([{windows_sql}]) period
             from {history} t where t.season={year}) where period is not null) t
             join {obs} h on {cond} group by {keys},period) to '{prefix}' (format parquet,compression zstd)""")
        parts.append(prefix)
    table(kind+'_roll',f"select * from read_parquet({parts})")
    for key in ['game','week']:
        name=kind+'_'+key
        sql=f"select * exclude(grain) from {kind}_roll where grain='{key}'"
        save(name,sql)
        save(name,sql+f" and cutoff>timestamptz '{stamp}' and latest_source<timestamptz '{stamp}'",'production')
    for part in parts:
        Path(part).unlink()

if __name__=='__main__':
    generate()
