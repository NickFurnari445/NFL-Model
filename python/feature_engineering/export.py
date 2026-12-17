"""Weekly static shards keep the browser independent of DuckDB and Parquet."""
from base import *
import gzip
from collections import defaultdict
from itertools import groupby

WEB=ROOT.parent/'public'/'analytics'
WEB.mkdir(parents=True,exist_ok=True)
R='store/research/'
fields=['epa','pass_epa','rush_epa','success','pass_success','rush_success','explosive','pressure','sack','yards','points_drive','points','plays','proe','adot','neutral_pace']
periods=['season','last8','last4','last2','previous','ew','home','away','last_qb']
def encode(x):
    return json.dumps(x,separators=(',',':'),allow_nan=False)
def write(name,obj):
    if name.suffix=='.gz':
        name.write_bytes(gzip.compress(encode(obj).encode(),compresslevel=6,mtime=0))
    else:
        name.write_text(encode(obj),encoding='utf8')
def verify(path,obj):
    if json.loads(gzip.decompress(path.read_bytes()) if path.suffix=='.gz' else path.read_text())!=obj:
        raise ValueError(path)
def web(test=False):
    publish=verify if test else write
    data=defaultdict(dict)
    teams=[r[0] for r in q(f"select distinct team from '{R}baseline.parquet' order by team").fetchall()]
    indices={t:i for i,t in enumerate(teams)}
    seasons=defaultdict(list)
    first_future=False
    for sy,w,dt in q(f"""select distinct season,week,cutoff from '{R}baseline.parquet'
      where grain='week' order by cutoff""").fetchall():
        if dt>datetime.fromisoformat(stamp):
            if first_future:continue
            first_future=True
        seasons[sy].append(w)
        data[sy,w]={'cutoff':dt.isoformat(),'rows':{},'adj':{},'schemes':{}}
    measures=','.join(f'round({s}_{k},5),{s}_{k}_n' for k in fields for s in ['o','d'])
    for y,w,t,p,g,*row in q(f"select season,week,team,period,games,{measures} from '{R}team_week.parquet'").fetchall():
        if (y,w) in data:
            data[y,w]['rows'].setdefault(p,{})[t]=[g,*row]
    for y,w,t,m,*row in q(f"""select distinct b.season,b.week,b.team,r.metric,round(offense,5),round(defense,5),r.o_n,r.d_n
      from '{R}baseline.parquet' b join '{R}ratings.parquet' r using(season,cutoff,team)
      where b.grain='week'""").fetchall():
        if (y,w) in data:
            data[y,w]['adj'].setdefault(m,{})[t]=row
    for side in ['offensive','defensive']:
        query=f"""select season,week,team,dim,bucket,n,observed,round(epa,4),epa_n,round(success,4)
          from '{R}{side}_scheme.parquet' where grain='week' and period='season'
          order by season,week,team,dim,bucket"""
        cursor=q(query)
        while rows:=cursor.fetchmany(25000):
            for y,w,t,dim,bucket,*row in rows:
                if (y,w) in data:
                    data[y,w]['schemes'].setdefault(side+t,{}).setdefault(dim,[]).append([bucket,*row])
    for (y,w),result in data.items():
        publish(WEB/f'{y}-{w}.json.gz',result)
    stats={}
    for path in sorted(STORE.glob('*/*.parquet')):
        if path.parent.name=='models':
            continue
        stats[path.parent.name+'/'+path.stem]=q(f"select count(*) from '{path.as_posix()}'").fetchone()[0]
    meta=dict(seasons={str(k):v for k,v in seasons.items()},teams=teams,fields=fields,periods=periods,stamp=stamp,
        latest=list(list(data)[-1]),counts=stats,assets=len(imports))
    publish(ROOT.parent/'src/data/features.json',meta)
    print('Verified' if test else 'Published',len(data),'weekly snapshots')
if __name__=='__main__':
    web()
    web(True)
