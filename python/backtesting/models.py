"""Annual expanding origins. No access to prices. Fixed penalties, prequential Elo tuning."""
from data import *
from itertools import product
from collections import defaultdict
import heapq
VERSION='1.0.0'
LOCK=2025
GRID=list(product([12,24,36],[0.5,0.75,1.0],[False,True]))
RIDGE=50.
LOGIT=10.
def sigmoid(z):
    return 1/(1+np.exp(-np.clip(z,-32,32)))
def elo_features(fixtures,labels,params):
    k,carry,mov=params
    ratings=defaultdict(float);pending=[];last=None; wins=games=0;out=[]
    for f in fixtures:
        cutoff=datetime.fromisoformat(f['cutoff'])
        while pending and pending[0][0]<cutoff:
            _,_,h,a,delta,win=heapq.heappop(pending)
            ratings[h]+=delta;ratings[a]-=delta
            if win is not None:wins+=win; games+=1
        if f['season']!=last:
            if last is not None:
                for t in ratings:ratings[t]*=carry
            last=f['season']
        h,a=f['h'],f['a']
        diff=ratings[h]-ratings[a]
        # Smoothed historical home advantage in Elo units, held fixed within season.
        if not out or fixtures[len(out)-1]['season']!=last:
            hfa=400*math.log10((wins+1)/(games-wins+1))
        value=diff+hfa*int(f['home_field'])
        out.append(value)
        label=labels.get(f['game_id'])
        if not label:continue
        win=1.0 if label['home_win'] else 0.0 if label['away_win'] else .5
        scale=math.log1p(abs(label['margin'])) if mov and label['margin'] else 1
        delta=k*scale*(win-1/(1+10**(-value/400)))
        heapq.heappush(pending,(label['ended'],f['game_id'],h,a,delta,win if f['home_field'] else None))
    return np.array(out)

def design(records,groups):
    keys=[]
    for g in groups:
        if g=='context':keys+=GROUPS[g]
        else:keys+=[side+'_'+k for k in GROUPS[g] for side in ('h','a')]
    keys+=[k+'_missing' for k in keys.copy() if k not in ('home_field',)]
    return keys,np.array([[r[k] for k in keys] for r in records],float)

def fit(x,y,post,keys,model):
    # Entirely missing and constant columns are dropped using training data only.
    usable=np.isfinite(x).any(axis=0)
    med=np.zeros(x.shape[1])
    med[usable]=np.nanmedian(x[:,usable],axis=0)
    x=np.where(np.isnan(x),med,x)
    active=x.std(axis=0)>1e-9
    x=x[:,active];mean=x.mean(axis=0);std=x.std(axis=0)
    z=np.column_stack((np.ones(len(x)),(x-mean)/std))
    penalty=np.eye(z.shape[1]);penalty[0,0]=0
    if model in ('M0','M1'):
        beta=np.linalg.lstsq(z,y,rcond=None)[0]
    else:
        beta=np.linalg.solve(z.T@z+RIDGE*penalty,z.T@y)
    non=y[:,0]!=y[:,1]
    reg=(~post)
    tie=np.mean(~non[reg])
    a=z[non];b=(y[non,0]>y[non,1]).astype(float)
    coef=np.zeros(z.shape[1])
    for _ in range(40):
        p=sigmoid(a@coef)
        step=np.linalg.solve(a.T@((p*(1-p))[:,None]*a)+LOGIT*penalty,a.T@(b-p)-LOGIT*penalty@coef)
        coef+=step
        if np.max(abs(step))<1e-9:break
    # M0 uses unconditional non-tie home rate, equal neutral shares and pooled score mean.
    if model=='M0':
        beta[:]=0; beta[0]=y.mean()
        coef[:]=0
        if len(coef)>1:
            home=x[:,0]==1
            gap=(y[home,0]-y[home,1]).mean()/2
            beta[1]=[gap*std[0],-gap*std[0]]
            beta[0]+=beta[1]*mean[0]/std[0]
            rate=np.mean(y[home&non,0]>y[home&non,1])
            coef[1]=math.log(rate/(1-rate))*std[0]
            coef[0]=coef[1]*mean[0]/std[0]
    return dict(keys=keys,median=med.tolist(),active=active.tolist(),mean=mean.tolist(),std=std.tolist(),
                scores=beta.tolist(),logistic=coef.tolist(),tie=float(tie),n=len(y))

def predict(fit,x,post):
    x=np.where(np.isnan(x),fit['median'],x)[:,fit['active']]
    z=np.column_stack((np.ones(len(x)),(x-fit['mean'])/fit['std']))
    scores=np.maximum(0,z@fit['scores'])
    tie=fit['tie']*(~post)
    ph=sigmoid(z@fit['logistic'])*(1-tie)
    return np.column_stack((scores,ph,1-ph-tie,tie))

def diagnostics(fit,x):
    x=np.where(np.isnan(x),fit['median'],x)[:,fit['active']]
    std=np.array(fit['std']);keys=np.array(fit['keys'])[fit['active']].tolist()
    z=(x-fit['mean'])/std
    corr=z.T@z/len(z)
    coef=np.array(fit['scores'])[1:]
    coeff=np.column_stack([coef,coef[:,0]-coef[:,1],coef.sum(axis=1),np.array(fit['logistic'])[1:]])
    vif=[]
    for j in range(len(keys)):
        a=np.delete(z,j,axis=1)
        err=np.mean((z[:,j]-a@np.linalg.lstsq(a,z[:,j],rcond=None)[0])**2)
        vif.append(float(1/err) if err>1e-10 else None)
    return dict(keys=keys,standardized=coeff.tolist(),original=(coeff/std[:,None]).tolist(),vif=vif,
        condition=float(np.linalg.cond(z)),correlations=corr.tolist(),columns=['home','away','margin','total','home_log_odds'])

def train(records,fixtures,labels):
    ids=[r['game_id'] for r in records]
    seasons=np.array([f['season'] for f in fixtures])
    post=np.array([f['post'] for f in fixtures])
    y=np.array([[labels.get(i,{}).get(k) for k in ('hs','aws')] for i in ids],float)
    done=np.isfinite(y[:,0])
    margin=y[:,0]-y[:,1]
    origins=[2018,2019,2020,2021,2022,2023,2024,LOCK]
    trainsets={yr:(seasons<yr)&done for yr in origins}
    testsets={yr:(seasons==yr if yr<LOCK else seasons>=LOCK) for yr in origins}
    for yr in origins:
        assert max(labels[ids[i]]['ended'] for i in np.where(trainsets[yr])[0])<min(datetime.fromisoformat(fixtures[i]['cutoff']) for i in np.where(testsets[yr])[0])
    elo={p:elo_features(fixtures,labels,p) for p in GRID}
    def choose(yr):
        valid=(seasons>=2021)&(seasons<yr)&done
        if not valid.any():return (24,.75,False)
        def loss(params):
            prob=1/(1+10**(-elo[params][valid]/400))
            return np.mean((prob-(np.sign(margin[valid])+1)/2)**2)
        return min(GRID,key=loss)
    params={str(yr):choose(yr) for yr in origins}
    output=[];fitted={};diag={};folds=[];ablate=[]
    for model,groups in MODELS.items():
        if model=='M0':keys=['home_field'];x=np.array([[int(f['home_field'])] for f in fixtures],float)
        elif model!='M1':keys,x=design(records,groups)
        residuals=[]
        for yr in origins:
            tr=trainsets[yr];te=testsets[yr]
            if model=='M1':
                keys=['elo_advantage'];x=elo[params[str(yr)]][:,None]
            f=fit(x[tr],y[tr],post[tr],keys,model)
            projections=predict(f,x[te],post[te])
            folds.append(dict(model=model,origin=yr,train=int(tr.sum()),test=int((done&te).sum()),
                max_train_season=int(max(seasons[tr])),training_ids=uid([ids[i] for i in np.where(tr)[0]]),
                preprocess_id=uid(f),residual_n=len(residuals)))
            if yr==LOCK:
                fitted[model]=f
                diag[model]=diagnostics(f,x[tr])
                diag[model]['missing_pct']=dict(zip(keys,(100*np.isnan(x[tr]).mean(axis=0)).tolist()))
            if yr>=2021:
                errors=np.array(residuals)
                intervals=np.quantile(errors,[.1,.9],axis=0)
                if yr==LOCK:fitted[model]['error_quantiles']=intervals.tolist()
                for idx,(hs,aws,ph,pa,pt) in zip(np.where(te)[0],projections):
                    info=fixtures[idx]
                    pred=dict(game_id=ids[idx],model=model,season=int(seasons[idx]),week=info['week'],
                        phase='POST' if post[idx] else 'REG',home=info['h'],away=info['a'],cutoff=info['cutoff'],
                        origin=yr,home_score=float(hs),away_score=float(aws),margin=float(hs-aws),total=float(hs+aws),
                        ph=float(ph),pa=float(pa),pt=float(pt),missing=[keys[k] for k in np.where(np.isnan(x[idx]))[0]])
                    for j,name in enumerate(['home_score','away_score','margin','total']):
                        for sign,offset in zip(['low','high'],intervals[:,j]):
                            val=float(pred[name]+offset)
                            pred[name+'_'+sign]=val if j==2 else max(0,val)
                    output.append(pred)
            if 2021<=yr<LOCK and model in ('M2','M3','M4'):
                for g in groups:
                    if g=='context':continue
                    kk,xx=design(records,[k for k in groups if k!=g])
                    reduced=fit(xx[tr],y[tr],post[tr],kk,model)
                    alt=predict(reduced,xx[te],post[te])
                    for i,idx in enumerate(np.where(te)[0]):
                        def metrics(v):
                            return [abs(v[0]-v[1]-margin[idx]),abs(v[0]+v[1]-sum(y[idx])),(v[2]-int(margin[idx]>0))**2]
                        ablate.append(dict(model=model,removed=g,season=yr,game_id=ids[idx],
                            **dict(zip(['margin_mae_delta','total_mae_delta','brier_delta'],np.subtract(metrics(alt[i]),metrics(projections[i])).tolist()))))
            if yr<LOCK:
                err=y[te]-projections[:,:2]
                residuals.extend(np.column_stack([err,err[:,0]-err[:,1],err.sum(axis=1)]).tolist())
    return output,dict(version=VERSION,elo=params,fits=fitted,folds=folds),diag,ablate
