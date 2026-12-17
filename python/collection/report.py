from fetch import ROOT,REPORT,now,write
from metrics import CADENCE,FIELDS,ABSENT,P

def span(years):
    years=sorted(set(years))
    if not years:return 'None'
    if years==[0]:return 'Reference'
    if len(years)>1 and len(years)==years[-1]-years[0]+1:
        return f'{years[0]}–{years[-1]}'
    return ', '.join(map(str,years))

def percent(n,d):
    return round(100*n/d,3) if d else None

def publish(profile,counts,labels,datasets,errors,inventory):
    tables=[]
    metrics=[]
    detail=['# FieldIQ availability audit','','Generated '+now()+'. Scope starts in 2016. Current season is partial. All percentages use every imported row of that source and season, including inapplicable plays. Nulls, NaNs, empty strings and explicit unknown markers are missing. A missing file has no denominator. A zero flag is observed. Key completeness is the share with every candidate key component present, not league completeness. See profiles.json for all column types, missing counts and key definitions.','',
    '[nflverse releases](https://github.com/nflverse/nflverse-data/releases) · [Publisher cadence](https://nflreadr.nflverse.com/articles/nflverse_data_schedule.html) · [Participation dictionary](https://nflreadr.nflverse.com/articles/dictionary_participation.html) · [FTN dictionary](https://nflreadr.nflverse.com/articles/dictionary_ftn_charting.html)','',
    '## Dataset coverage','','Source | Seasons | Rows | Complete keys % | Excess keys | Retrieved UTC | Expected cadence','---|---|---:|---:|---:|---|---']
    for name,items in sorted(datasets.items()):
        rows=[r for r in profile if r['source']==name]
        n=sum(r['rows'] for r in rows)
        row=dict(name=name,seasons=span(r['season'] for r in rows),rows=n,
                 complete=percent(n-sum(r['missing_key'] for r in rows),n),
                 excess=sum(r['excess'] for r in rows),updated=max(i[1] for i in items),frequency=CADENCE[name])
        tables.append(row)
        detail.append(' | '.join(map(str,row.values())))
    issues=[]
    for r in profile:
        if r['exact']:
            issues.append([r['source'],r['season'],'Exact duplicate rows beyond first',r['exact']])
        for field,total in r['flags'].items():
            if total:
                issues.append([r['source'],r['season'],field,total])
    detail+=['','## Review flags','','Counts outside 0–11 are flagged, retained and counted as present. Repeat keys are excess rows among complete keys. Exact repeats include rows with incomplete keys. Do not add the two counts.','','Dataset | Year | Check | Rows','---|---|---|---:']+[' | '.join(map(str,x)) for x in issues]
    detail+=['','## Observed variables','','Metric | Source | Column | Populated seasons | Missing % | Cadence | Interpretation','---|---|---|---|---:|---|---']
    yearly=['','## By season','','Metric | Source | Year | Rows | Missing | Missing %','---|---|---|---:|---:|---:']
    for source,fields in FIELDS.items():
        for col,(title,note) in fields.items():
            parts=counts[source,col]
            n=sum(x[0] for x in parts.values())
            missing=sum(x[1] for x in parts.values())
            row=dict(metric=title,source=source,column=col,seasons=span(y for y,(a,b) in parts.items() if a>b),
                     missing=percent(missing,n),frequency=CADENCE[source],note=note)
            metrics.append(row)
            detail.append(' | '.join(map(str,row.values())))
            for y,(total,m) in sorted(parts.items()):
                yearly.append(f'{title} | {source} | {y} | {total} | {m} | {percent(m,total)}')
    detail+=['','## Coverage labels','','Each label shares the missing percentage of its parent field. Other observed labels are not missing. Counts are charted rows, not coverage rates.','','Label | Field | Seasons | Count','---|---|---|---:']
    families=[]
    for col,years in labels.items():
        for value in sorted(set().union(*years.values())):
            row=[value,col,span(y for y in years if value in years[y]),sum(x.get(value,0) for x in years.values())]
            detail.append(' | '.join(map(str,row)))
            if col.startswith('defense_'):families.append(row)
    detail+=['','## Unavailable direct measures','','No verified column or seasons. Missing rate and update frequency are undefined.','']+[f'- **{k}** — {v}' for k,v in ABSENT.items()]
    detail+=['','## Processing issues','']+(errors or ['No failed files. See duplicate and missing-key diagnostics above.'])+yearly
    (REPORT/'availability.md').write_text('\n'.join(detail)+'\n',encoding='utf8')
    write(ROOT.parent/'src/data/coverage.json',dict(checked=inventory['checked'],generated=now(),
          files=len(inventory['files']),processed=sum(map(len,datasets.values())),tables=tables,
          metrics=metrics,unavailable=ABSENT,labels=families,errors=errors,issues=issues))
