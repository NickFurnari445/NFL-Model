"""Build and archive forecasts from the latest verified feature store."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
from evaluate import *

def run():
    generated=now()
    imports=json.loads(Path('reports/imports.json').read_text())
    retrieved=max(i['retrieved'] for i in imports)
    if retrieved>=generated:raise ValueError('Future source vintage')
    # Verify Phase 2 and 3 were built together.
    phase3=json.loads((ROOT.parent/'src/data/features.json').read_text())
    if phase3['stamp']!=retrieved or len(imports)!=phase3['assets']:
        raise ValueError('Refresh processed features before forecasting')
    source=snapshot('features')
    if audit()!=182:raise ValueError('Review changed feature registry')
    r,f,l,m=assemble(generated)
    policy=dict(version=VERSION,training_before=LOCK,models=MODELS,groups=GROUPS,grid=GRID,
        ridge=RIDGE,logistic=LOGIT,regular=['REG'],post=['WC','DIV','CON','SB'])
    append('policies',policy)
    p,a,d,ab=train(r,f,l)
    model_id=append('models',a)
    print('Final training sizes:',[(model,fit['n']) for model,fit in a['fits'].items()])
    for key,obj in [('model_diagnostics',d),('training_folds',a['folds'])]:
        Path('reports/'+key+'.json').write_bytes(encode(obj))
    ablations=pl.DataFrame(ab)
    ablations.write_parquet(OUT/'ablation_games.parquet')
    ablations.group_by('model','removed').agg(pl.col('margin_mae_delta','total_mae_delta','brier_delta').mean()).sort('model','removed').write_csv('reports/ablations.csv')
    code={x.name:blob(x) for x in Path(__file__).resolve().parent.glob('*.py')}
    objects={file.name:blob(file) for file in OUT.glob('*') if file.name in ['features.parquet','lineage.parquet','labels.parquet','fixtures.json','benchmarks.parquet']}
    info=dict(version=VERSION,generated=generated,feature_vintage=source,retrieved=retrieved,
        model_id=model_id,policy=uid(policy),objects=objects,code=code)
    sid=append('inputs',info)
    report=export(p,f,l,m,generated,sid,info,dashboard())
    from report import report as write_review
    write_review()
    outputs={file.name:blob(file) for file in [OUT/'hindcasts.parquet',OUT/'ablation_games.parquet',
        *[ROOT/'reports'/k for k in ['model_metrics.csv','model_diagnostics.json','calibration.csv','ablations.csv','model_feature_audit.csv']]]}
    append('evaluations',dict(snapshot=sid,objects=outputs,classification='reconstructed'))
    print('Archived snapshot',sid)
    for row in report:
        if row['group']=='period' and row['phase']=='ALL':
            print(*[row[k] for k in ['model','period','n','accuracy','brier','log_loss','margin_mae','total_mae']])

if __name__=='__main__':
    run()
