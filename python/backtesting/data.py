"""Assemble home/away snapshots, preserving targets and archived prices separately."""
from pathlib import Path
import sys,os,json,csv,math
from datetime import datetime,timezone
import duckdb
import numpy as np
import polars as pl
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from vintage import ROOT,ARCH,append,uid,now,digest,blob,snapshot,encode
os.chdir(ROOT)
OUT=ROOT/'store'/'models'
OUT.mkdir(exist_ok=True)
TRAD='points yards turnover'.split()
ADV='epa pass_epa rush_epa success explosive cpoe sack proe neutral_pace possessions'.split()
TRENDS=['epa','pass_epa','rush_epa','success']
def groups():
    both=lambda fields:[s+'_'+k for s in ['o','d'] for k in fields]
    return {'context':['home_field','rest_delta'],
            'basic':both(TRAD),'basic_recent':['r_'+x for x in both(TRAD)],
            'season':both(ADV),'recent':['r_'+x for x in both(TRENDS)],
            'ratings':['adj_'+x for x in both(TRENDS)],
            'quarterback':['qb_epa','qb_success','qb_games'],
            'personnel':['returning_targets']}
GROUPS=groups()
MODELS={'M0':[],'M1':['elo'],'M2':['context','basic','basic_recent'],
        'M3':['context','season','recent'],'M4':['context','season','recent','ratings','quarterback','personnel']}
def audit():
    output=[]
    for row in csv.DictReader(open('reports/feature_registry.csv',encoding='utf8')):
        key=row['feature']
        use=[m for m,gs in MODELS.items() if any(key in GROUPS.get(g,[]) for g in gs)]
        reason='season and/or rolling input' if use else 'excluded to limit redundancy or scope'
        if key.startswith('rating.'):
            use=['M4'];reason='pre-cutoff simultaneous ridge'
        if key.startswith('market.'):reason='no quote timestamp, benchmark only'
        if 'pressure' in key or key.startswith('scheme.') or key.startswith('matchup.'):
            reason='charting delay or deferred scheme modeling'
        if key.startswith('player.'):reason='player models deferred'
        if key in ['o_pass_epa','o_success']:reason+=' and prior QB starts'
        if key=='player.targets':use=['M4'];reason='only prior target volume for personnel continuity'
        if key=='player.snap_share':use=['M4'];reason='previous game offensive appearance only'
        if key.startswith('personnel.'):reason='inconsistent historical publication metadata'
        output.append(dict(feature=key,models=' '.join(use),decision=reason))
    pl.DataFrame(output).write_csv('reports/model_feature_audit.csv')
    return len(output)

def get_overrides(path,created):
    if not path.exists():return []
    events=json.loads(path.read_text())
    for e in events:
        if not e['source'].strip() or not e['author'].strip():raise ValueError('Overrides need provenance')
        if not datetime.fromisoformat(e['as_of'])<=datetime.fromisoformat(created):raise ValueError('Invalid override time')
        if set(e)-{'as_of','author','source','game_id','team','qb','out','available'}:raise ValueError(e)
        if set(e.get('out',[]))&set(e.get('available',[])):raise ValueError(e)
    return sorted(events,key=lambda e:datetime.fromisoformat(e['as_of']))

def assemble(created):
    con=duckdb.connect()
    q=con.execute
    q("set timezone='UTC';set threads=4")
    def rows(sql):
        r=q(sql)
        cols=[c[0] for c in r.description]
        return [dict(zip(cols,t)) for t in r.fetchall()]
    q("""create view fixtures as select game_id,season,week,home_team_std h,away_team_std a,
        location='Home' home_field,game_type<>'REG' post,kickoff cutoff,observed_kickoff
        from 'processed/games.parquet' join 'store/audit/cutoffs.parquet' using(game_id,season,week);
        create view outcomes as select game_id,home_score hs,away_score aws,home_score-away_score margin,
        home_score+away_score total,home_score>away_score home_win,home_score<away_score away_win,
        home_score=away_score tie,last_snap ended from 'processed/games.parquet'
        join 'store/audit/cutoffs.parquet' using(game_id) where home_score is not null;
        create view history as select * from 'store/audit/team_lineage.parquet' where grain='game';
        create view obs as select * from 'store/labels/team_observations.parquet';
        create view people as select * from 'store/labels/player_observations.parquet'""")
    q("copy outcomes to 'store/models/labels.parquet' (format parquet)")
    q("copy (select game_id,spread_line,total_line from 'processed/games.parquet') to 'store/models/benchmarks.parquet' (format parquet)")
    fixtures=rows('select * from fixtures order by cutoff,game_id')
    labels={r['game_id']:r for r in rows('select * from outcomes')}
    market={r['game_id']:r for r in rows("from 'store/models/benchmarks.parquet'")}
    names=dict(q("select gsis_id,display_name from 'processed/players.parquet'").fetchall())
    overrides=get_overrides(ROOT/'overrides.json',created)
    active={}
    for e in overrides:
        f=next((x for x in fixtures if x['game_id']==e['game_id'] and e['team'] in [x['h'],x['a']]),None)
        if f is None: raise ValueError('Unknown team/game override')
        if e['game_id'] in labels or f['cutoff']<=datetime.fromisoformat(created):continue
        for pid in [*e.get('out',[]),*e.get('available',[]),*([e['qb']] if e.get('qb') else [])]:
            if pid not in names:raise ValueError('Unknown player '+pid)
        active[e['game_id'],e['team']]=e
    fields=GROUPS['season']+GROUPS['basic']
    def wide(period,keys,prefix):
        return ','.join(f"max({key}) filter(period='{period}') as {prefix}{key}" for key in keys)
    roll=rows(f"""select game_id,team,max(prior_starter) qb,max(latest_source) latest,
        {wide('season',fields,'')},{wide('last4',[k[2:] for k in GROUPS['recent']+GROUPS['basic_recent']],'r_')}
        from 'store/research/team_game.parquet' group by game_id,team""")
    inputs={(r['game_id'],r['team']):r for r in roll}
    rat={(r['cutoff'],r['team'],r['metric']):r for r in rows("from 'store/research/ratings.parquet'")}
    prior={(g,t):k for g,t,k in q("select game_id,team,start_ts from history where rn=1 and season=sy").fetchall()}
    # Only observed possessions with PBP classifications; not used by the five baselines.
    interactions={(g,t):v for g,t,v in q("""select game_id,team,weighted_offense from 'store/research/interactions.parquet'
      where dim='pass_depth' and lower(bucket)='deep'""").fetchall()}
    history={}
    for r in rows("select team,qb,season,last_snap,game_id,o_pass_epa,o_pass_epa_n,o_success,o_success_n from obs order by last_snap"):
        history.setdefault((r['team'],r['qb']),[]).append(r)
    targets={}
    for g,t,p,n,played in q("""select h.game_id,h.team,p.player_key,sum(p.targets),
        bool_or(h.rn=1 and (p.snap_share>0 or p.targets>0)) from history h join people p on h.source_id=p.game_id and h.team=p.team
        where h.rn<=4 group by all having sum(p.targets)>0""").fetchall():
        targets.setdefault((g,t),[]).append((p,n,bool(played)))
    records=[];meta=[];lineage=[]
    for f in fixtures:
        gid=f['game_id'];date=f['cutoff'];season=f['season']
        rec={'game_id':gid,'home_field':int(f['home_field']),'neutral':int(not f['home_field'])}
        info={**f,'cutoff':date.isoformat()};rests=[]
        for side in ['h','a']:
            team=f[side];key=gid,team
            r=inputs.get(key,{})
            if r and r['latest']>=date:raise ValueError(gid)
            change=active.get(key,{})
            qb=change.get('qb',r.get('qb'))
            info[side+'_qb']=names.get(qb,qb)
            info[side+'_qb_id']=qb
            info[side+'_override']=change or None
            if qb in change.get('out',[]):raise ValueError('Specify replacement QB or null')
            starts=[x for x in history.get((team,qb),[]) if x['last_snap']<date and season-1<=x['season']<=season]
            v={k:r.get(k) for k in fields+GROUPS['recent']+GROUPS['basic_recent']}
            for m in TRENDS:
                a=rat.get((date,team,m),{})
                if a and a['latest_source']>=date: raise ValueError('future rating')
                v['adj_o_'+m]=a.get('offense')
                v['adj_d_'+m]=a.get('defense')
            v['qb_games']=len(starts) if qb else None
            for k,src in [('qb_epa','o_pass_epa'),('qb_success','o_success')]:
                n=sum(x[src+'_n'] for x in starts)
                v[k]=sum(x[src]*x[src+'_n'] for x in starts if x[src]!=None)/n if n else None
            usage=targets.get(key,[])
            total=sum(x[1] for x in usage)
            v['returning_targets']=sum(n for p,n,played in usage if (played or p in change.get('available',[])) and p not in change.get('out',[]))/total if total else None
            v['deep_interaction']=interactions.get(key)
            v['rest']=(date-prior[key]).total_seconds()/86400 if key in prior else None
            rests.append(v['rest'])
            lineage.append(dict(game_id=gid,team=team,cutoff=date,latest=r.get('latest'),qb=qb))
            rec.update({side+'_'+k:val for k,val in v.items()})
        for k in v:
            h,a=rec['h_'+k],rec['a_'+k]
            rec[k+'_delta']=h-a if h is not None and a is not None else None
        for k,val in list(rec.items()):
            if k!='game_id':rec[k+'_missing']=int(val is None)
        records.append(rec);meta.append(info)
    for k,data in [('features',records),('lineage',lineage)]:
        pl.DataFrame(data,infer_schema_length=None).write_parquet(OUT/(k+'.parquet'))
    (OUT/'fixtures.json').write_bytes(encode(meta))
    assert len(records)==len({x['game_id'] for x in records})
    return records,meta,labels,market
