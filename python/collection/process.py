"""Build canonical partitions and audit point-in-time fields without imputing."""
from collections import defaultdict
import json
import re
import polars as pl
from fetch import ROOT, RAW, REPORT, digest, now, write
from metrics import B,F,G,J,P,CADENCE,FIELDS,NAMES,ABSENT

OUT = ROOT/'processed'
TEAMS = dict(OAK='LV',SD='LAC',STL='LA',LAR='LA',JAC='JAX',WSH='WAS',WFT='WAS',
             ARZ='ARI',GNB='GB',KAN='KC',NWE='NE',NOR='NO',SFO='SF',TAM='TB',LVR='LV')
KEYS = {G:'game_id',P:'game_id play_id',F:'game_id play_id',B:'game_id play_id',
        'Weekly stats':'game_id team player_key','Snaps':'game_id team player_key',
        'Rosters':'season team player_key','Injuries':'season week team player_key',
        'Depth charts':'season week club_code gsis_id formation depth_position depth_team',
        'Player crosswalk':'gsis_id'}
profile=[]
counts=defaultdict(dict)
labels=defaultdict(dict)
datasets=defaultdict(list)
errors=[]
C=pl.col

def blank(c,dtype):
    x=C(c)
    if dtype==pl.String:
        return x.fill_null('').str.strip_chars().is_in(['','NA','N/A','NULL','UNKNOWN'])
    if dtype.is_float():
        return x.is_null() | x.is_nan()
    return x.is_null()

def audit(name,year,d):
    absent=d.select([blank(c,t).sum().alias(c) for c,t in d.schema.items()]).row(0,named=True)
    for col in FIELDS.get(name,{}):
        counts[name,col][year]=[d.height,absent.get(col,d.height)]
    if name==P:
        for col in ['defense_coverage_type','defense_man_zone_type','route','offense_formation']:
            if col in d:
                labels[col][year]=dict(d.filter(~blank(col,d.schema[col])).group_by(col).len().sort(col).iter_rows())
    if name==J:
        return
    key=KEYS.get(name,'season season_type week team_abbr player_key').split()
    if 'dt' in d:
        key='dt team pos_grp_id pos_id pos_slot pos_rank gsis_id'.split()
    if 'club_code' in key and 'club_code' not in d:
        key='season week team gsis_id'.split()
    valid=d.select(key).filter(pl.all_horizontal([~blank(c,d.schema[c]) for c in key]))
    repeats=valid.height-valid.n_unique()
    if repeats:
        collisions=valid.group_by(key).len().filter(C('len')>1).sort(key)
        collisions.write_parquet(OUT/f'duplicates-{name}-{year}.parquet')
    exact=d.height-d.unique().height if repeats or valid.height<d.height else 0
    flags={c:int(d[c].sum()) for c in d.columns if c.endswith('_out_of_range')}
    profile.append(dict(source=name,season=year,rows=d.height,key=key,missing_key=d.height-valid.height,
                        exact=exact,flags=flags,
                        excess=repeats,missing=absent,types={c:str(t) for c,t in d.schema.items()}))

def canonical(d,year,name):
    if 'nflverse_game_id' in d:
        d=d.with_columns(game_id=C('nflverse_game_id'))
    if 'nflverse_play_id' in d:
        d=d.with_columns(play_id=C('nflverse_play_id'))
    if name==P:
        d=d.with_columns(week=C('game_id').str.split('_').list.get(1,null_on_oob=True))
    if 'season' not in d and year:
        d=d.with_columns(season=pl.lit(year))
    for col in ('season','week','play_id'):
        if col in d:
            if d.schema[col].is_float() and d.filter(C(col)!=C(col).floor()).height:
                raise ValueError('Noninteger '+col)
            d=d.with_columns(C(col).cast(pl.Int64))
    if 'week' in d and d.filter(~C('week').is_between(0,25)).height:
        raise ValueError('Invalid week')
    if 'game_id' in d and d.schema['game_id']!=pl.String:
        raise ValueError('Non-string game_id')
    if 'dt' in d:
        d=d.with_columns(snapshot_utc=C('dt').str.to_datetime(time_zone='UTC'))
    d=d.with_columns([C(c).str.strip_chars().str.to_uppercase().replace(TEAMS).alias(c+'_std')
        for c in 'team opponent team_abbr club_code posteam defteam home_team away_team possession_team opponent_team recent_team'.split() if c in d])
    for col in ('n_blitzers','n_pass_rushers','number_of_pass_rushers','n_defense_box','defenders_in_box','n_offense_backfield'):
        if col in d:
            if not d.schema[col].is_numeric():
                raise TypeError(col)
            d=d.with_columns((~C(col).is_between(0,11)).fill_null(False).alias(col+'_out_of_range'))
    if name=='Snaps':
        d=d.join(crosswalk,on='pfr_player_id',how='left',validate='m:1')
    if name not in (B,P,F,G):
        col=next(x for x in ('gsis_id','player_gsis_id','player_id') if x in d)
        code=C(col).cast(pl.String).str.strip_chars()
        d=d.with_columns(player_key=pl.when(code.str.contains(r'^\d{2}-\d{7}$')).then(code))
    return d

def process(item):
    global crosswalk
    path=RAW/item['file']
    if digest(path)!=item['sha256']:
        raise ValueError('Checksum mismatch')
    d=pl.read_parquet(path)
    if d.height!=item['rows']:
        raise ValueError('Row count mismatch')
    name=NAMES.get(item['dataset'],'NGS '+path.stem[4:])
    if name=='Player crosswalk':
        crosswalk=(d.select(pl.col('pfr_id').alias('pfr_player_id'),'gsis_id').drop_nulls()
                   .unique().filter(C('pfr_player_id').is_unique()))
    match=re.search(r'20\d\d$',path.stem)
    year=int(match[0]) if match else None
    d=canonical(d,year,name)
    if 'season' in d:
        if year and d.filter(C('season')!=year).height:
            raise ValueError('Season mismatch')
        d=d.filter(C('season')>=2016)
    if d.is_empty():
        raise ValueError('No in-scope rows')
    years=sorted(d['season'].unique()) if 'season' in d else [0]
    for y in years:
        part=d.filter(C('season')==y) if len(years)>1 else d
        audit(name,y,part)
    temp=OUT/(path.stem+'.part')
    d.write_parquet(temp)
    temp.replace(OUT/path.name)
    datasets[name].append((years,item['retrieved'],path.name))
    print(path.name,d.height,flush=True)

def join_coverage():
    files={f for name in (B,P) for _,_,f in datasets[name]}
    keys=['game_id','play_id']
    for f in sorted(files):
        if not f.startswith('play_by_play'):
            continue
        y=int(f[-12:-8])
        part=f'pbp_participation_{y}.parquet'
        plays=pl.read_parquet(OUT/f,columns=keys+['week','season','posteam_std','defteam_std','epa'])
        if part in files:
            cov=pl.read_parquet(OUT/part,columns=keys+['defense_coverage_type'])
            cov=cov.filter(pl.struct(keys).is_unique())
            plays=plays.join(cov,on=keys,how='left',validate='m:1')
        else:
            plays=plays.with_columns(defense_coverage_type=pl.lit(None,dtype=pl.String))
        ok=(pl.struct(keys).is_unique() & ~blank('defense_coverage_type',pl.String)
            & C('posteam_std').is_not_null() & C('defteam_std').is_not_null())
        plays=plays.with_columns(coverage_epa=pl.when(ok).then(C('epa')))
        audit(J,y,plays)
        plays.write_parquet(OUT/f'coverage_{y}.parquet')

def main():
    items=json.loads((REPORT/'imports.json').read_text())
    inventory=json.loads((REPORT/'inventory.json').read_text())
    if sorted(inventory['files'])!=sorted(x['file'] for x in items):
        raise ValueError('Incomplete import manifest')
    for item in sorted(items,key=lambda i:i['dataset']!='players'):
        try:
            if 'error' in item:
                raise ValueError(item['error'])
            process(item)
        except Exception as err:
            errors.append(item['file']+': '+str(err)[:180])
            print(errors[-1],flush=True)
    join_coverage()
    write(REPORT/'profiles.json',profile)
    write(REPORT/'categories.json',labels)
    from report import publish
    publish(profile,counts,labels,datasets,errors,inventory)
    if errors:
        raise SystemExit('Partial processing')

if __name__=='__main__':
    main()
