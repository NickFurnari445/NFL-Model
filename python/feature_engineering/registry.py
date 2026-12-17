"""Machine-readable feature definitions. Availability is observed, not inferred from filenames."""
from base import *
from teams import metrics,extra
from players import all_fields
from schemes import dimensions
import csv

def registry():
    rows=[]
    def add(feature,source,formula,n,seasons,definition,missing='Null without observations; no imputation',dtype='DOUBLE',
            limitation='Revised source, historical use is research only',timing='Postgame; retrieval gate',eligibility='After verified retrieval only'):
        rows.append(dict(feature=feature,definition=definition,source=source,formula=formula,dtype=dtype,
            observed_seasons=','.join(map(str,seasons)),publication=timing,missing=missing,sample=n,
            predictive=eligibility,limitations=limitation))
    def years(name,cols):
        expressions=','.join(f'count({k})' for k in cols)
        records=q(f'select season,{expressions} from {name} group by season order by season').fetchall()
        return {k:[r[0] for r in records if r[i+1]] for i,k in enumerate(cols)}
    all_years=[t[0] for t in q('select distinct season from team_obs order by season').fetchall()]
    team_fields={**metrics,**extra}
    observed=years('team_obs',['o_'+k for k in team_fields])
    for prefix,unit in [('o_','Offense'),('d_','Opponent offense allowed')]:
        for k,code in team_fields.items():
            delayed=k=='pressure'
            add(prefix+k,'Participation + PBP' if delayed else 'PBP + final score',
                'mean('+code+')' if k in metrics else code,prefix+k+'_n',observed['o_'+k],
                unit+' · '+k.replace('_',' '),timing='After postseason since 2023' if delayed else 'After game window, revisions possible')
    observed=years('player_obs',list(all_fields))
    for k,(top,den) in all_fields.items():
        add('player.'+k,'weekly statistics + snaps + PBP + injury reports',f'({top}) / ({den})',k+'_n',
            observed[k],'Player '+k.replace('_',' '),limitation='Per observed game or pooled denominator. No routes-run or verified inactive list.')
    source_years=dict(q('select dim,list(distinct season order by season) from split_obs join games using(game_id) group by dim').fetchall())
    for dim,code in dimensions.items():
        delayed=dim in ('coverage','man_zone','shell_proxy','off_personnel','def_personnel','formation','pressure','box_participation','rush_box_participation')
        src='participation' if delayed else 'PBP' if dim in ('pass_depth','pass_location','direction','gap','shotgun') else 'FTN'
        for stat,formula,count in [('frequency','n / observed','observed'),('epa','sum(epa) / epa_n','epa_n'),('success','count(epa>0) / epa_n','epa_n')]:
            add('scheme.'+dim+'.'+stat,src+' + PBP',code+' ; '+formula,count,source_years[dim],
                'Offensive or defensive '+stat+' by '+dim,
                limitation='Derived proxy, no observed pre-snap shell' if dim=='shell_proxy' else 'Sparse categories, provider definitions vary',
                timing='After postseason since 2023' if delayed else 'Postgame, revisions possible')
    for name,formula in dict(o_rate='o_n/o_obs',d_rate='d_n/d_obs',o_epa='offensive bucket mean',d_epa='allowed bucket mean',
        o_adj='(o_epa*o_epa_n+k*mu)/(o_epa_n+k)',d_adj='(d_epa*d_epa_n+k*mu)/(d_epa_n+k)',
        o_rate_adj='(o_n+k_rate*base_rate)/(o_obs+k_rate)',d_rate_adj='(d_n+k_rate*base_rate)/(d_obs+k_rate)',
        weighted_offense='d_rate*o_epa',weighted_allowed='o_rate*d_epa',relative_offense='d_rate*(o_epa-mu)',
        relative_allowed='o_rate*(d_epa-mu)',shrunk_offense='d_rate_adj*o_adj',shrunk_allowed='o_rate_adj*d_adj',
        shrunk_relative_offense='d_rate_adj*(o_adj-mu)',shrunk_relative_allowed='o_rate_adj*(d_adj-mu)',
        efficiency_product='o_epa*d_epa',relative_product='(o_epa-mu)*(d_epa-mu)',adjusted_product='(o_adj-mu)*(d_adj-mu)').items():
        add('matchup.'+name,'Paired profiles',formula,'o_n,d_n,o_epa_n,d_epa_n,league_n',all_years,
            'Matched category interaction, '+name.replace('_',' '),limitation='Availability follows underlying dimension. Overlap only, no renormalization.')
    for m in ['epa','pass_epa','rush_epa','success']:
        for unit in ['offense','defense']:
            add('rating.'+unit+'.'+m,'team observations','league + jointly fitted ridge deviation, 180 day half-life',
                'o_n or d_n',all_years,'Opponent-adjusted '+m+' '+unit,limitation='Unbounded linear estimate. Not DVOA.')
    for dim in ['coverage','man_zone','pressure','blitz','passer_id']:
        for key,code in [('epa','mean(epa)'),('success','mean(epa>0)')]:
            add('player_split.'+dim+'.'+key,'PBP + participation / FTN',code,'n',source_years.get(dim,all_years),
              'Role-conditioned '+key+' per credited involvement',limitation='Shared play result, not isolated player value',
              timing='After postseason for 2023+ participation; otherwise postgame')
    for name,col in [('snapshot','snapshot'),('injury','date_modified')]:
        add('personnel.'+name,'Depth or injury report','latest available before cutoff','one player',
            years('personnel',[col])[col],'Dated personnel evidence',dtype='TIMESTAMPTZ',timing='Source timestamp plus retrieval',
            eligibility='Research only' if name=='injury' else 'After verified retrieval only')
    for key in ['spread_line','total_line']:
        add('market.'+key,'Schedule','Blocked, no timestamped quotes','0',[],'Historical line',
            timing='Unknown',eligibility='Blocked',limitation='Schedule lines cannot establish timing')
    with Path('reports/feature_registry.csv').open('w',newline='',encoding='utf8') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    print(len(rows),'registry entries')

if __name__=='__main__':
    registry()
