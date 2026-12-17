"""Offline reconciliation. Run after processing, including before a deployment."""
import json
import polars as pl
from fetch import ROOT, RAW, REPORT, digest, write
from metrics import NAMES, P, F, B, G

def check(condition, reason):
    if not condition:
        raise ValueError(reason)

def verify():
    out=ROOT/'processed'
    site=json.loads((ROOT.parent/'src/data/coverage.json').read_text())
    manifests=json.loads((REPORT/'imports.json').read_text())
    check(not site['errors'] and len(manifests)==site['processed']==site['files'],'Incomplete pipeline')
    games=pl.read_parquet(out/'games.parquet')
    known=set(games['home_team_std'])
    check(len(known)==32,'Review franchise mapping')
    result=[]
    totals={}
    for entry in manifests:
        file=entry['file']
        check(digest(RAW/file)==entry['sha256'],file)
        name=NAMES.get(entry['dataset'],'NGS '+file[4:-8])
        frame=pl.scan_parquet(out/file)
        cols=frame.collect_schema()
        team_cols=[c for c in cols if c.endswith('_std')]
        keys=[c for c in ('season','week','play_id','game_id','player_key','dt') if c in cols]
        d=frame.select(team_cols+keys).collect()
        totals[name]=totals.get(name,0)+d.height
        for c in team_cols:
            check(set(d[c])-known<={None,''},file+' '+c)
        if 'season' in d:
            check(d['season'].min()>=2016,file)
        if 'player_key' in d:
            check(d['player_key'].drop_nulls().str.contains(r'^\d{2}-\d{7}$').all(),file)
        if name in (B,F,P,G):
            key=['game_id'] if name==G else ['game_id','play_id']
            check(d.select(key).drop_nulls().unique().height==d.height,file+' key error')
    check(totals=={row['name']:row['rows'] for row in site['tables']},'Website total mismatch')
    for year in sorted(games['season'].unique()):
        season=games.filter(pl.col('season')==year)
        final=season.filter(pl.col('result').is_not_null())
        row=dict(season=year,scheduled=season.height,results=final.height,
                 results_with_both_lines=final.drop_nulls(['spread_line','total_line']).height)
        playfile=f'play_by_play_{year}.parquet'
        if any(x['file']==playfile for x in manifests):
            cov=pl.read_parquet(out/f'coverage_{year}.parquet')
            plays=pl.read_parquet(out/playfile,columns=['game_id','play_id','qb_dropback','pass_attempt'])
            joined=plays.join(cov,on=['game_id','play_id'],validate='1:1')
            check(joined.height==plays.height==cov.height,'Join loss')
            dropbacks=joined.filter(pl.col('qb_dropback')==1)
            row.update(plays=plays.height,latest_week=cov['week'].max(),
                       eligible=cov['coverage_epa'].count(),dropbacks=dropbacks.height,
                       labeled_dropbacks=dropbacks['defense_coverage_type'].count())
        result.append(row)
    write(REPORT/'reconciliation.json',result)
    print('Verified',len(manifests),'assets and',sum(totals.values()),'source rows')
    print('Completed results, both lines, eligible plays, dropbacks, labeled dropbacks:')
    print([sum(x.get(c,0) for x in result) for c in ('results','results_with_both_lines','eligible','dropbacks','labeled_dropbacks')])

if __name__=='__main__':
    verify()
