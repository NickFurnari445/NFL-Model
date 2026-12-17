from models import *

def summary(rows):
    n=len(rows)
    vals=lambda k:np.array([r[k] for r in rows],float)
    mean=lambda a:round(float(np.mean(a)),6) if len(a) else None
    root=lambda a:round(float(np.sqrt(np.mean(a*a))),6) if len(a) else None
    hm,aw=vals('hs'),vals('aws')
    decided=hm!=aw
    probabilities=np.column_stack([vals(k) for k in ['ph','pa','pt']])
    truth=np.column_stack([hm>aw,hm<aw,hm==aw])
    correct=np.where(vals('ph')==vals('pa'),.5,(vals('ph')>vals('pa'))==(hm>aw))
    result=dict(n=n,decisions=int(sum(decided)),accuracy=mean(correct[decided]),
      brier=mean((vals('ph')-(hm>aw))**2),brier3=mean(np.sum((probabilities-truth)**2,axis=1)),
      log_loss=mean(-np.log(np.maximum(1e-12,probabilities[truth]))),home_bias=mean(vals('ph')-(hm>aw)))
    for k,actual in [('margin',hm-aw),('total',hm+aw),('home_score',hm),('away_score',aw)]:
        err=vals(k)-actual
        result[k+'_mae']=mean(abs(err));result[k+'_rmse']=root(err)
        result[k+'_bias']=mean(err)
        result[k+'_coverage']=mean((actual>=vals(k+'_low'))&(actual<=vals(k+'_high')))
        result[k+'_residual_p10'],result[k+'_residual_p50'],result[k+'_residual_p90']=np.quantile(-err,[.1,.5,.9]).round(4).tolist()
    team=np.r_[hm-vals('home_score'),aw-vals('away_score')]
    result.update(team_mae=mean(abs(team)),team_rmse=root(team))
    for name,line,actual in [('margin','spread_line',hm-aw),('total','total_line',hm+aw)]:
        valid=np.isfinite(vals(line))
        diff=(vals(line)-actual)[valid]
        result['market_'+name+'_n']=int(sum(valid))
        result['market_'+name+'_mae']=mean(abs(diff))
        result['market_'+name+'_rmse']=root(diff)
    return result

def evaluate(preds,labels,market,classification='reconstructed'):
    scores=[]; breakdown=[]; calibration=[]
    for p in preds:
        gid=p['game_id']
        if gid not in labels:continue
        y=labels[gid];m=market[gid]
        stage='validation' if p['season']<LOCK else 'holdout'
        scores.append({**p,**m,'hs':y['hs'],'aws':y['aws'],'period':stage,'evaluation':classification})
    groups=defaultdict(list)
    for r in scores:
        line=r['spread_line']
        fav='pick' if not line else 'home favorite' if line>0 else 'away favorite'
        pick='home' if r['ph']>=r['pa'] else 'away'
        confidence=max(r['pa'],r['ph'])
        for key,val in [('period','all'),('season',r['season']),('week',str(r['season'])+'-'+str(r['week'])),
                        ('home',r['home']),('away',r['away']),('favorite',fav),
                        ('confidence',int(confidence*10)*10),('selection','pick' if not line else 'favorite' if fav.startswith(pick) else 'underdog')]:
            groups[r['model'],r['period'],r['phase'],key,str(val)].append(r)
        groups[r['model'],r['period'],'ALL','period','all'].append(r)
        groups[r['model'],r['period'],'ALL','season',str(r['season'])].append(r)
    for (model,period,phase,key,val),g in sorted(groups.items()):
        group=dict(model=model,period=period,phase=phase,group=key,value=val)
        breakdown.append({**group,**summary(g)})
        if key=='period':
            for b in range(10):
                cell=[r for r in g if min(9,int(r['ph']*10))==b]
                if cell:
                    calibration.append(dict(**group,bin=b,n=len(cell),forecast=round(sum(r['ph'] for r in cell)/len(cell),5),
                      observed=round(sum(r['hs']>r['aws'] for r in cell)/len(cell),5)))
    return scores,breakdown,calibration

def verify_past(fixtures,labels,stamp):
    # Never score a reconstructed row as a captured forecast.
    latest={}
    by_id={x['game_id']:x for x in fixtures}
    for path in (ARCH/'predictions').glob('*.json'):
        r=json.loads(path.read_text())
        if uid(r)!=path.stem:raise ValueError('Prediction archive has changed')
        for p in r['predictions']:
            gid=p['game_id']
            if gid not in labels or not by_id[gid]['observed_kickoff']:continue
            if not r['retrieved']<=r['data_cutoff']<=r['created']<by_id[gid]['cutoff']:continue
            key=(gid,p['model'],r['version'])
            if key not in latest or latest[key][0]<r['created']:
                latest[key]=(r['created'],{**p,'model':p['model']+'-'+r['version'],'capture':path.stem})
    return [v for _,v in latest.values()]

def export(preds,fixtures,labels,market,created,snapshot_id,info,report):
    scores,metrics,cal=evaluate(preds,labels,market)
    pl.DataFrame(scores,infer_schema_length=None).write_parquet(OUT/'hindcasts.parquet')
    pl.DataFrame(metrics,infer_schema_length=None).write_csv('reports/model_metrics.csv')
    pl.DataFrame(cal).write_csv('reports/calibration.csv')
    verified=verify_past(fixtures,labels,created)
    measured=evaluate(verified,labels,market,'verified')[1] if verified else []
    Path('reports/verified.json').write_bytes(encode(measured))
    live=[];by_id={r['game_id']:r for r in fixtures}
    for p in preds:
        if p['game_id'] not in labels and p['cutoff']>created:
            f=by_id[p['game_id']]
            live.append({**p,**{k:v for k,v in f.items() if '_qb' in k or '_override' in k},'neutral':not f['home_field']})
    capture=now()
    live=[p for p in live if p['cutoff']>capture]
    archive=dict(created=capture,data_cutoff=created,retrieved=info['retrieved'],version=VERSION,
        snapshot=snapshot_id,model_id=info['model_id'],predictions=live)
    record_id=append('predictions',archive)
    # Public exports contain no override author or notes.
    games=[{k:(bool(v) if k.endswith('_override') else round(v,6) if isinstance(v,float) else v)
            for k,v in p.items() if k not in ('h_qb_id','a_qb_id')} for p in live]
    small=[r for r in metrics if r['group'] in ('period','season')]
    selected=['model','period','phase','group','value','n','accuracy','brier','log_loss','margin_mae','margin_rmse',
        'total_mae','total_rmse','team_mae','team_rmse','margin_coverage','total_coverage','market_margin_mae','market_margin_rmse','market_total_mae','market_total_rmse']
    web=dict(version=VERSION,created=capture,freshness=info['retrieved'],snapshot=snapshot_id,
         record=record_id,verified=len(set(r['game_id'] for r in verified)),games=games,
         results=[{k:r[k] for k in selected} for r in small],calibration=cal,rankings=report)
    webfile=ROOT.parent/'src/data/forecasts.json'
    webfile.write_bytes(encode(web))
    directory=ROOT.parent/'public/backtests'
    directory.mkdir(exist_ok=True,parents=True)
    for model in MODELS:
        points=[[r['season'],r['week'],r['phase'],r['game_id'],round(r['margin'],3),r['hs']-r['aws'],round(r['total'],3),r['hs']+r['aws']] for r in scores if r['model']==model]
        (directory/(model+'.json')).write_bytes(encode(points))
    print('Captured',len(live),'forecasts',record_id)
    return metrics

def dashboard():
    return duckdb.sql("""select team,round(o_epa,3) as offense,round(d_epa,3) as defense,round(o_success*100,1) as success,o_epa_n as plays
        from 'store/research/team_week.parquet' where period='season' and cutoff=(
          select min(cutoff) from 'store/production/team_week.parquet') order by o_epa-d_epa desc""").fetchall()
