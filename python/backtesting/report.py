"""Build readable review files from the exported forecast and scored predictions."""
from pathlib import Path
import json,csv
ROOT=Path(__file__).resolve().parents[1]
reports=ROOT/'reports'

def report():
    data=json.loads((ROOT.parent/'src/data/forecasts.json').read_bytes())
    diag=json.loads((reports/'model_diagnostics.json').read_bytes())
    with (reports/'upcoming.csv').open('w',encoding='utf8',newline='') as f:
        keys=['game_id','cutoff','model','away','home','away_score','home_score','pa','ph','pt','margin','total',
              'margin_low','margin_high','total_low','total_high','a_qb','h_qb','missing']
        w=csv.DictWriter(f,fieldnames=keys,extrasaction='ignore')
        w.writeheader()
        w.writerows(data['games'])
    with (reports/'coefficients.csv').open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f)
        w.writerow(['model','feature','training_missing_pct','VIF','target','per_sd','per_unit'])
        for model,d in diag.items():
            for i,key in enumerate(d['keys']):
                for j,target in enumerate(d['columns']):
                    w.writerow([model,key,d['missing_pct'][key],d['vif'][i] or 'singular',target,
                         d['standardized'][i][j],d['original'][i][j]])
    lines=['# FieldIQ baseline evaluation','',
        f"Snapshot {data['snapshot']} · v{data['version']} · {data['created']}",'',
        'Reconstructed historical evaluation. All data is from the local nflverse archive. Revisions limit historical publication certainty.',
        f"Fully verified scored fixtures in the captured forecast archive: {data['verified']}.", '',
        'See [methods](../backtesting/README.md), [all breakdowns](model_metrics.csv), [calibration](calibration.csv), [ablations](ablations.csv), [coefficients](coefficients.csv) and [all forecast rows](upcoming.csv).','']
    for period in ('validation','holdout'):
        for phase in ('ALL','REG','POST'):
            lines+=['## '+period.title()+' · '+phase,'',
              'Model | Games | Accuracy | Home Brier | Log loss | Margin MAE / RMSE | Total MAE / RMSE | Team MAE / RMSE | Margin / total coverage',
              '---|---:|---:|---:|---:|---:|---:|---:|---:']
            subset=[r for r in data['results'] if r['period']==period and r['phase']==phase and r['group']=='period']
            for r in subset:
                lines.append(('{model} | {n} | {accuracy:.2%} | {brier:.4f} | {log_loss:.4f} | '
                    '{margin_mae:.2f} / {margin_rmse:.2f} | {total_mae:.2f} / {total_rmse:.2f} | '
                    '{team_mae:.2f} / {team_rmse:.2f} | {margin_coverage:.2%} / {total_coverage:.2%}').format(**r))
            if subset:
                lines+=['',('Archived market margin MAE / RMSE {market_margin_mae:.2f} / {market_margin_rmse:.2f}. '
                    'Total MAE / RMSE {market_total_mae:.2f} / {market_total_rmse:.2f}. Quote timing unknown.').format(**subset[0]),'']
    lines+=['## Full seasons and available partial seasons','','Model | Year | Games | Accuracy | Brier | Margin MAE | Total MAE','---|---:|---:|---:|---:|---:|---:']
    for r in sorted(data['results'],key=lambda x:(x['model'],x['value'])):
        if r['phase']=='ALL' and r['group']=='season':
            lines.append('{model} | {value} | {n} | {accuracy:.2%} | {brier:.4f} | {margin_mae:.2f} | {total_mae:.2f}'.format(**r))
    lines+=['','## Largest standardized margin associations','','Signed change in projected home margin for one training standard deviation with other inputs fixed. Collinear inputs make individual coefficients unstable.','','Model | Feature | Points','---|---|---:']
    for model in ('M2','M3','M4'):
        d=diag[model]
        for key,b in sorted(zip(d['keys'],d['standardized']),key=lambda x:-abs(x[1][2]))[:6]:
            lines.append(f'{model} | {key} | {b[2]:+.3f}')
    lines+=['','## Upcoming games · M1','','Game | Away – home | Away win | Home win | Tie | Margin 80% | Total 80%','---|---:|---:|---:|---:|---:|---:']
    for r in data['games']:
        if r['model']=='M1':
            lines.append(('{game_id} | {away_score:.1f} – {home_score:.1f} | {pa:.1%} | {ph:.1%} | {pt:.1%} | '
                '{margin_low:.1f} to {margin_high:.1f} | {total_low:.1f} to {total_high:.1f}').format(**r))
    (reports/'baseline_evaluation.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
if __name__=='__main__':report()
