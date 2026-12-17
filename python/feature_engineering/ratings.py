"""Simultaneous league-centered offense and defense ridge estimates."""
from base import *
import numpy as np
import pyarrow as arrow
from teams import names

def ratings():
    fields=['epa','pass_epa','rush_epa','success']
    ids={t:i for i,(t,) in enumerate(q('select distinct team from sides order by team').fetchall())}
    data=db.sql("select * from team_obs order by kickoff,team").to_arrow_table().to_pydict()
    a,b=[np.array([ids[t] for t in data[k]]) for k in ('team','opp')]
    end=np.array([x.timestamp() for x in data['last_snap']])
    year=np.array(data['season'])
    samples={field:(np.array(data['o_'+field+'_n']),np.array(data['o_'+field],dtype=float)) for field in fields}
    output=[]
    for cutoff,season in q("select distinct cutoff,season from targets order by cutoff").fetchall():
        mask=(year>=season-1)&(year<=season)&(end<cutoff.timestamp())
        if not mask.any():continue
        age=(cutoff.timestamp()-end[mask])/86400
        decay=2**(-age/180)
        u,v=a[mask],32+b[mask]
        latest=float(end[mask].max())
        for field in fields:
            n=samples[field][0][mask]
            y=samples[field][1][mask]
            w=n*decay
            y=np.nan_to_num(y)
            if not w.sum():continue
            league=np.average(y,weights=w)
            # Each observation has two nonzero design entries.
            def totals(weight):
                return np.bincount(u,weight,minlength=64)+np.bincount(v,weight,minlength=64)
            penalty=np.mean(n)
            cross=np.bincount(u*64+v,w,minlength=4096).reshape(64,64)
            beta=np.linalg.solve(cross+cross.T+np.diag(totals(w)+penalty),totals((y-league)*w))
            sample=totals(n)
            for team,i in ids.items():
                output.append(dict(cutoff=cutoff,season=season,team=team,metric=field,league=league,
                    offense=league+beta[i] if sample[i] else None,defense=league+beta[i+32] if sample[i+32] else None,
                    o_n=int(sample[i]),d_n=int(sample[i+32]),latest_source=datetime.fromtimestamp(latest,timezone.utc),
                    penalty=penalty))
    db.register('rating_rows',arrow.Table.from_pylist(output))
    table('ratings','select * from rating_rows')
    save('ratings')
    save('ratings',f"select * from ratings where cutoff>timestamptz '{stamp}'",'production')

def baselines():
    # One game of prior team data, regularized with one game of prior league data.
    cols=','.join(f"sum({k}*{k}_n)/nullif(sum({k}_n),0) {k},avg({k}_n) {k}_size,sum({k}_n)::int {k}_n" for k in names)
    table('league_prior',f'select season+1 season,{cols} from team_obs group by 1')
    cols=[]
    for k in names:
        n=f'coalesce(c.{k}_n,0)'
        m=f'coalesce(p.{k}_n,0)'
        prior=f'((coalesce(p.{k}*{m},0)+l.{k}*l.{k}_size)/nullif({m}+l.{k}_size,0))'
        cols.append(f"""coalesce((coalesce(c.{k}*{n},0)+{prior}*l.{k}_size)/nullif({n}+l.{k}_size,0),c.{k}) {k},
             {n} {k}_n,{m} {k}_prior_n,l.{k}_n {k}_league_n""")
    table('baseline',f"""select t.*, {','.join(cols)} from targets t left join league_prior l using(season)
        left join team_roll c on c.cutoff=t.cutoff and c.team=t.team and c.grain=t.grain and c.period='season'
        left join team_roll p on p.cutoff=t.cutoff and p.team=t.team and p.grain=t.grain and p.period='previous'""")
    save('baseline')
    save('baseline',f"select * from baseline where cutoff>timestamptz '{stamp}'",'production')

if __name__=='__main__':
    ratings()
    baselines()
