"""Inventory releases, then update changed assets atomically."""
import hashlib, json, re, time, os
os.environ['NFLREADPY_CACHE']='off'
os.environ['NFLREADPY_TIMEOUT']='120'
from pathlib import Path
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor
import requests
import polars as pl
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import vintage
from nflreadpy.downloader import NflverseDownloader

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT/'raw'
REPORT = ROOT/'reports'
for folder in (RAW, REPORT, ROOT/'processed'):
    folder.mkdir(exist_ok=True)
sources = dict(schedules='games', pbp_participation='pbp_participation', ftn_charting='ftn_charting',
               nextgen_stats='ngs', injuries='injuries', depth_charts='depth_charts',
               snap_counts='snap_counts', rosters='roster', stats_player='stats_player_week',
               pbp='play_by_play', players='players')

def now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')

def write(path, obj):
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(obj, indent=2), encoding='utf8')
    tmp.replace(path)

def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def fetch(item):
    tag, name, asset = item
    file = RAW/name
    meta = file.with_suffix('.json')
    record = dict(dataset=tag, file=name, url=asset['browser_download_url'],
                  upstream=asset['updated_at'], asset=asset['id'])
    prev={}
    if meta.exists() and file.exists():
        prev = json.loads(meta.read_text())
        if prev['asset']==record['asset'] and prev['upstream']==record['upstream'] and digest(file)==prev['sha256']:
            vintage.raw(prev,file)
            return prev
        if digest(file)==prev['sha256']:
            vintage.raw(prev,file)
    for attempt in range(3):
        try:
            frame = NflverseDownloader().download('nflverse-data', tag+'/'+name)
            if frame.is_empty():
                raise ValueError('Empty import')
            tmp = file.with_suffix('.part')
            frame.write_parquet(tmp)
            record.update(rows=frame.height, retrieved=now(), sha256=digest(tmp))
            vintage.raw(record,tmp,prev.get('sha256'))
            tmp.replace(file)
            write(meta, record)
            print(name, frame.height, flush=True)
            return record
        except Exception as error:
            reason = str(error).split('?')[0][:240]
            print(name, reason, flush=True)
            time.sleep(2**attempt)
    return dict(record, error=reason)

if __name__=='__main__':
    r=requests.get('https://api.github.com/repos/nflverse/nflverse-data/releases?per_page=100',timeout=90)
    r.raise_for_status()
    releases={x['tag_name']:x['assets'] for x in r.json()}
    jobs=[]
    for tag,prefix in sources.items():
        for a in releases[tag]:
            name=a['name']
            if re.fullmatch(prefix+r'(_(20[0-9]{2}|passing|receiving|rushing))?\.parquet',name):
                year=re.search(r'20\d\d',name)
                if year and int(year[0])<2016:
                    continue
                jobs.append((tag,name,a))
    missing=set(sources)-{tag for tag,_,_ in jobs}
    if missing:
        raise RuntimeError('No matching files for '+str(missing))
    print(len(jobs),'published files',flush=True)
    write(REPORT/'inventory.json',dict(checked=now(),files=[name for _,name,_ in jobs]))
    with ThreadPoolExecutor(4) as pool:
        results=list(pool.map(fetch,jobs))
    write(REPORT/'imports.json',results)
    if any('error' in x for x in results):
        print('Partial import. See imports.json.')
        raise SystemExit(2)
