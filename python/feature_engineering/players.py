from base import *
from teams import roll

count_fields='attempts carries targets receptions passing_yards rushing_yards receiving_yards passing_tds rushing_tds receiving_tds fantasy_points fantasy_points_ppr'.split()
ratios={'snap_share':('offense_pct','1'),'target_share':('targets','team_targets'),
'carry_share':('carries','team_carries'),'opportunity_share':('carries+targets','team_carries+team_targets'),
'rz_share':('rz_events','rz_team'),'yards_attempt':('passing_yards','attempts'),
'yards_carry':('rushing_yards','carries'),'yards_target':('receiving_yards','targets'),
'catch_rate':('receptions','targets'),'air_share':('receiving_air_yards','if(team_air>0,team_air,null)'),
'adot':('receiving_air_yards','targets'),'wopr':('1.5*targets/nullif(team_targets,0)+0.7*receiving_air_yards/if(team_air>0,team_air,null)','1'),
'half_ppr':('(fantasy_points+fantasy_points_ppr)/2','1'),
'absence_delta':('absence_change','1')}
all_fields={**{f:(f,'1') for f in count_fields},**ratios}
def observations():
    table('stats',f"""select game_id,team_std team,player_key,position,{','.join(count_fields)},receiving_air_yards,
        sum(targets) over w team_targets,sum(carries) over w team_carries,sum(receiving_air_yards) over w team_air
        from {source('stats_player_week_')} window w as (partition by game_id,team_std)""")
    table('snaps',f"""select game_id,team_std team,player_key,position,offense_snaps,
        if(offense_pct between 0 and 1,offense_pct,null) offense_pct from {source('snap_counts_')}""")
    table('reports',f"""select season,week,team_std team,player_key,position,report_status,date_modified
        from {source('injuries_')} where player_key is not null
        qualify row_number() over(partition by season,week,team_std,player_key order by date_modified desc nulls last,report_status)=1""")
    table('red',"""select game_id,off team,coalesce(receiver,rusher) player_key,count(*) rz_events,
      sum(count(*)) over(partition by game_id,off) rz_team from plays where rz and coalesce(receiver,rusher) is not null group by 1,2,3""")
    table('rolegame',"""with reported as (select game_id,r.* from reports r join sides using(season,week,team) where pts is not null),
      records as (select game_id,team,player_key,coalesce(a.position,b.position,r.position) position,
        a.* exclude(game_id,team,player_key,position),b.offense_pct,b.offense_snaps,r.report_status,r.date_modified,
        case when a.player_key is not null and a.attempts+a.carries+a.targets=0 then 'observed_no_opportunity'
        when a.player_key is not null then 'observed_stats'
        when b.offense_snaps>0 then 'snaps_no_stats' when b.offense_snaps=0 then 'zero_offense_snaps'
        when r.report_status='Out' then 'reported_out_no_appearance' else 'unverified_missing' end status
        from stats a full join snaps b using(game_id,team,player_key)
        full join reported r using(game_id,team,player_key))
      select r.*,s.kickoff,s.last_snap,s.at_home,s.qb,s.season,s.week,
        case when r.targets is not null and z.rz_team is not null then coalesce(p.rz_events,0) end rz_events,z.rz_team,
        r.targets/nullif(r.team_targets,0) share_now
      from records r join sides s using(game_id,team)
      left join red p using(game_id,team,player_key)
      left join (select distinct game_id,team,rz_team from red) z using(game_id,team)
      where r.position in ('QB','WR','TE','RB') and player_key is not null""")
    # Only link a documented Out with no observed participation to prior teammate usage.
    table('with_absence',"""with prior as (select *,avg(share_now) over w past_share,count(share_now) over w prior_n
      from rolegame window w as (partition by player_key,team order by kickoff rows between 4 preceding and 1 preceding)),
      absent as (select game_id,team,player_key missing_id from prior where status='reported_out_no_appearance' and prior_n>0)
      select p.*,a.absent_count,if(a.absent_count>0,share_now-past_share,null) absence_change from prior p
      left join (select game_id,team,count(*) absent_count from absent group by all) a using(game_id,team)""")
    def calc(k,top,den):
        value=f'({top})/nullif(({den}),0)'
        return f"{value} {k},if({value} is null,0,({den}))::int {k}_n"
    cols=','.join(calc(k,*expr) for k,expr in all_fields.items())
    table('player_obs',f"""select game_id,team,player_key,position,kickoff,last_snap,at_home,qb,season,week,status,
        report_status,date_modified,absent_count,prior_n,{cols} from with_absence""")
    save('player_observations','select * from player_obs','labels')
    check('select count(*) from (select game_id,player_key,team from player_obs group by all having count(*)>1)')

def candidates():
    table('depth',f"""select distinct team_std team,player_key,pos_abb position,snapshot_utc from
      {source('depth_charts_')} where pos_abb in ('QB','RB','WR','TE') and player_key is not null and snapshot_utc is not null""")
    table('personnel',"""with last_depth as (select t.*,max(d.snapshot_utc) snapshot from targets t left join
      (select distinct team,snapshot_utc from depth) d on t.team=d.team and d.snapshot_utc<t.cutoff
      and d.snapshot_utc>t.cutoff-interval 28 day group by all),
      active as (select t.*,d.player_key,d.position from last_depth t join depth d
        on t.team=d.team and t.snapshot=d.snapshot_utc
        qualify row_number() over(partition by t.cutoff,t.grain,d.player_key order by t.snapshot desc,t.team,d.position)=1),
      recent as (select t.game_id,t.season,t.week,t.team,t.opp,t.at_home,t.cutoff,t.grain,t.snapshot,
        h.player_key,h.position from last_depth t join hist a on t.team=a.team and t.cutoff=a.cutoff
        and t.grain=a.grain and a.rn<=4 join player_obs h on a.source_id=h.game_id and a.team=h.team
        where t.snapshot is null and h.status not in ('unverified_missing','reported_out_no_appearance')
        and not exists(select 1 from player_obs newer where newer.player_key=h.player_key
        and newer.kickoff>h.kickoff and newer.last_snap<t.cutoff and newer.team<>h.team)
        qualify row_number() over(partition by t.cutoff,t.grain,h.player_key order by h.kickoff desc)=1),
      pool as (select * from active union all select * from recent)
      select p.*,r.report_status,r.date_modified from pool p left join reports r
        on r.team=p.team and r.season=p.season and r.week=p.week and r.player_key=p.player_key and r.date_modified<p.cutoff""")
    save('personnel')
    save('personnel',f"""select * exclude(report_status,date_modified) from personnel
      where cutoff>timestamptz '{stamp}' and snapshot<=timestamptz '{stamp}'""",'production')
    table('player_hist',"""select t.game_id,t.season,t.week,t.team,t.cutoff,t.grain,t.player_key,t.position,
      p.game_id source_id,p.team source_team,p.last_snap ended,p.season sy,p.at_home was_home,p.qb,h.last_qb,
      row_number() over(partition by t.grain,t.cutoff,t.team,t.player_key order by p.kickoff desc) rn
      from personnel t join player_obs p on t.player_key=p.player_key and p.last_snap<t.cutoff
        and p.season between t.season-1 and t.season and p.status not in ('reported_out_no_appearance','unverified_missing')
      left join hist h on h.team=t.team and h.cutoff=t.cutoff and h.grain=t.grain and h.rn=1""")
    save('player_lineage','select * from player_hist','audit')
    roll('player','player_obs','player_hist',list(all_fields))

def splits():
    table('player_split_obs',"""with roles as (select game_id,play_id,passer player_key,'passer' role_type from plays
        union all select game_id,play_id,receiver,'target' from plays
        union all select game_id,play_id,rusher,'rusher' from plays),
        events as (select r.*,b.dim,b.bucket,b.epa from roles r join buckets b using(game_id,play_id)
          where b.dim in ('man_zone','coverage','pressure','blitz')
          union all select r.*,'passer_id',p.passer,p.epa from roles r join plays p using(game_id,play_id)
          where r.role_type='target' and p.passer is not null)
      select game_id,player_key,role_type,dim,bucket,sum(epa) total,count(epa) n,countif(epa>0) wins
      from events where player_key is not null group by all""")
    table('player_splits',"""select h.game_id,h.grain,h.team,h.season,h.week,h.cutoff,h.player_key,s.role_type,s.dim,s.bucket,
        sum(s.n) n,sum(s.total)/nullif(sum(s.n),0) epa,sum(s.wins)/nullif(sum(s.n),0) success,max(h.ended) latest_source
        from player_hist h join player_split_obs s on h.source_id=s.game_id and h.player_key=s.player_key
        group by all""")
    save('player_splits')
    save('player_splits',f"select * from player_splits where cutoff>timestamptz '{stamp}'",'production')
if __name__=='__main__':
    observations()
    candidates()
    splits()
