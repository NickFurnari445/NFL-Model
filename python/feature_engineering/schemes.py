from base import *

def personnel(field,groups):
    return "||'-'||".join('('+ '+'.join(f"coalesce(try_cast(regexp_extract({field},'([0-9]+) {pos}\\b',1) as int),0)" for pos in group.split())+')::varchar' for group in groups)

dimensions={
'coverage':'if(dbk,cov,null)','man_zone':'if(dbk,mz,null)',
'shell_proxy':"""case when dbk and cov in ('COVER_1','COVER_3') then 'closed_proxy'
when dbk and cov in ('COVER_2','2_MAN','COVER_4') then 'open_proxy'
when dbk and cov is not null then 'ambiguous:'||cov end""",
'off_personnel':"case when op<>'' then "+personnel('op',['RB FB','TE','WR'])+" end",
'def_personnel':"case when dp<>'' then "+personnel('dp',['DL DT DE NT','LB OLB ILB MLB','DB CB S SS FS'])+" end",
'formation':'formation','motion':'motion','play_action':'pa','rpo':'rpo',
'blitz':'if(dbk,blitz,null)','pressure':'if(dbk,pressure,null)',
'box_participation':'box_p::int','box_ftn':'box_f::int','rush_box':'if(rush,box_f::int,null)',
'rush_box_participation':'if(rush,box_p::int,null)',
'pass_depth':'pass_length','pass_location':'pass_location','direction':'run_location','gap':'run_gap',
'shotgun':'shotgun::int','qb_location':'alignment'}
def events():
    pairs=','.join(f"struct_pack(dim:='{k}',bucket:=({v})::varchar)" for k,v in dimensions.items())
    table('buckets',f"""select game_id,play_id,off,def,epa,b.dim dim,b.bucket bucket from
    (select game_id,play_id,off,def,epa,unnest([{pairs}]) b from plays)
    where b.bucket is not null and b.bucket<>''""")
    table('split_obs',"""select game_id,off,def,dim,bucket,count(*)::int n,count(epa)::int ne,
      sum(epa) total,countif(epa>0) wins from buckets group by all""")
    save('split_obs',group='labels')

def profiles():
    # Sparse category rows, denominators always computed over the whole observed dimension.
    for side,team in [('offensive','off'),('defensive','def')]:
        sql=f"""with grouped as (
        select t.game_id,t.grain,t.season,t.week,t.team,t.opp,t.cutoff,t.period,s.dim,s.bucket,
        max(t.ended) latest_source,sum(n)::int n,sum(ne)::int epa_n,sum(total) total,sum(wins) wins
        from (select *,unnest(['pool',if(sy=season,'season','previous'),if(rn<=8,'last8',null),
        if(rn<=4,'last4',null),if(rn<=2,'last2',null)]) period from hist where season=YEAR_TOKEN) t
        join split_obs s on t.source_id=s.game_id and t.team=s.{team} where period is not null
        group by all)
        select * exclude(total,wins),sum(n) over w as observed,n/(sum(n) over w) as frequency,
        total/nullif(epa_n,0) as epa,wins/nullif(epa_n,0) as success
        from grouped window w as (partition by grain,team,season,week,game_id,period,dim)"""
        for i,(year,) in enumerate(q("select distinct season from games order by season").fetchall()):
            cmd='create or replace table '+side+' as ' if not i else 'insert into '+side+' '
            q(cmd+sql.replace('YEAR_TOKEN',str(year)))
            print(side,year,flush=True)
        save(side+'_scheme','select * from '+side)
        save(side+'_scheme',f"select * from {side} where cutoff>timestamptz '{stamp}'",'production')
    table('league_splits',"""with pooled as (select season,week,dim,bucket,sum(epa*epa_n)/nullif(sum(epa_n),0) mu,
        sum(n) ln,sum(epa_n) league_n,avg(n) mean_cell from offensive where period='pool' and grain='week'
        group by all)
        select *,ln/sum(ln) over(partition by season,week,dim) base_rate from pooled""")
    # Prior equivalent to one typical team-game of that category, estimated on past data.
    table('interactions',"""with exposure as (select season,week,count(*) n_games from hist where grain='week' group by all),
        base as (select a.game_id,a.season,a.week,a.team,a.opp,a.cutoff,a.dim,a.bucket,a.n o_n,b.n d_n,
        a.epa_n o_epa_n,b.epa_n d_epa_n,a.observed o_obs,b.observed d_obs,
        a.frequency o_rate,b.frequency d_rate,a.epa o_epa,b.epa d_epa,l.mu,l.league_n,l.base_rate,
        greatest(a.latest_source,b.latest_source) latest_source,
        l.ln/nullif(e.n_games,0) k,l.ln/nullif(e.n_games*l.base_rate,0) k_rate
        from offensive a join defensive b on a.game_id=b.game_id and a.opp=b.team
        and a.period=b.period and a.dim=b.dim and a.bucket=b.bucket
        left join league_splits l on l.season=a.season and l.week=a.week and l.dim=a.dim and l.bucket=a.bucket
        left join exposure e on e.season=a.season and e.week=a.week
        where a.period='pool' and a.grain='game'),
        adjusted as (select *,
        (o_epa*o_epa_n+k*mu)/(o_epa_n+k) o_adj,(d_epa*d_epa_n+k*mu)/(d_epa_n+k) d_adj,
        (o_n+k_rate*base_rate)/(o_obs+k_rate) o_rate_adj,(d_n+k_rate*base_rate)/(d_obs+k_rate) d_rate_adj
        from base)
        select *,d_rate*o_epa weighted_offense,o_rate*d_epa weighted_allowed,
          d_rate*(o_epa-mu) relative_offense,o_rate*(d_epa-mu) relative_allowed,
          d_rate_adj*o_adj shrunk_offense,o_rate_adj*d_adj shrunk_allowed,
          d_rate_adj*(o_adj-mu) shrunk_relative_offense,o_rate_adj*(d_adj-mu) shrunk_relative_allowed,
          o_epa*d_epa efficiency_product,(o_epa-mu)*(d_epa-mu) relative_product,
          (o_adj-mu)*(d_adj-mu) adjusted_product
        from adjusted""")
    save('interactions')
    save('interactions',f"select * from interactions where cutoff>timestamptz '{stamp}'",'production')
if __name__=='__main__':
    events()
    profiles()
