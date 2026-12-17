"""Local append-only content-addressed archive. Working copies are disposable."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,shutil,os,uuid,sys
import polars as pl

ROOT=Path(__file__).resolve().parent
ARCH=ROOT/'vintages'
def now():
    return datetime.now(timezone.utc).isoformat()
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def encode(obj):
    return json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def uid(obj):
    return hashlib.sha256(encode(obj)).hexdigest()
def append(kind,obj):
    path=ARCH/kind/(uid(obj)+'.json')
    path.parent.mkdir(parents=True,exist_ok=True)
    if not path.exists():
        with path.open('xb') as f:f.write(encode(obj))
    if path.read_bytes()!=encode(obj): raise ValueError('Archive integrity failure')
    return path.stem
def blob(path):
    key=digest(path)
    target=ARCH/'objects'/key
    target.parent.mkdir(parents=True,exist_ok=True)
    if not target.exists():
        tmp=target.with_suffix('.'+uuid.uuid4().hex)
        shutil.copyfile(path,tmp)
        if digest(tmp)!=key: raise ValueError('Concurrent change: '+str(path))
        try: os.link(tmp,target)
        except FileExistsError: pass
        tmp.unlink()
    if digest(target)!=key:raise ValueError('Corrupt archive object '+key)
    return key

def raw(record,path,prior=None):
    key=blob(path)
    if key!=record['sha256']:raise ValueError(record['file'])
    scan=pl.scan_parquet(path)
    schema=scan.collect_schema()
    keys=[x for x in ['season','week'] if x in schema]
    if keys:
        coverage=scan.select(keys).unique().sort(keys).collect().to_dicts()
    elif 'nflverse_game_id' in schema:
        coverage=scan.select(pl.col('nflverse_game_id').str.slice(0,7).alias('season_week')).unique().sort('season_week').collect().to_dicts()
    else:
        coverage=[dict(season=record['file'][-12:-8] if record['file'][-12:-8].isdigit() else None,week=None)]
    return append('sources',dict(**record,coverage=coverage,previous_sha256=prior,
                  verified_publication=record.get('published_at_verified')))

def snapshot(kind):
    manifest=ROOT/'reports/imports.json'
    if not manifest.exists():return
    items=json.loads(manifest.read_text())
    files={'reports/imports.json':blob(manifest)}
    if kind=='raw':
        for item in items:
            if 'error' in item:continue
            files['raw/'+item['file']]=raw(item,ROOT/'raw'/item['file'])
    else:
        paths=list((ROOT/'processed').glob('*.parquet'))
        if kind=='features':
            paths+=[p for p in (ROOT/'store').glob('*/*.parquet') if p.parent.name!='models']
            paths+=list((ROOT/'feature_engineering').glob('*.py'))
            paths+=[ROOT/'reports/feature_registry.csv']
        files.update({p.relative_to(ROOT).as_posix():blob(p) for p in paths})
    identifier=uid(files)
    path=ARCH/kind/(identifier+'.json')
    if not path.exists():
        path.parent.mkdir(exist_ok=True,parents=True)
        with path.open('xb') as f:
            f.write(encode(dict(id=identifier,files=files,archived_at=now(),
                feature_generated_at=datetime.fromtimestamp(max(p.stat().st_mtime for p in (ROOT/'store/research').glob('*.parquet')),timezone.utc).isoformat() if kind=='features' else None)))
    if json.loads(path.read_text())['files']!=files:raise ValueError('vintage mismatch')
    print('Archived',kind,identifier,flush=True)
    return identifier

if __name__=='__main__':
    for stage in sys.argv[1:]:snapshot(stage)
