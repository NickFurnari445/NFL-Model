"""Regression checks against the immutable input and model versions in the web export."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import unittest
from evaluate import *

def get(kind,key):
    data=json.loads((ARCH/kind/(key+'.json')).read_bytes())
    assert uid(data)==key
    return data

class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.web=json.loads((ROOT.parent/'src/data/forecasts.json').read_bytes())
        cls.capture=get('predictions',cls.web['record'])
        cls.inputs=get('inputs',cls.capture['snapshot'])
        cls.state=get('models',cls.capture['model_id'])
        load=lambda k:pl.read_parquet(ARCH/'objects'/cls.inputs['objects'][k+'.parquet']).to_dicts()
        cls.x=load('features')
        cls.labels={r['game_id']:r for r in load('labels')}
        cls.fixtures=json.loads((ARCH/'objects'/cls.inputs['objects']['fixtures.json']).read_bytes())
        cls.scores=pl.read_parquet(OUT/'hindcasts.parquet').to_dicts()
        cls.pred=cls.scores+cls.capture['predictions']

    def test_unique_games_and_labels(self):
        ids=[r['game_id'] for r in self.x]
        self.assertEqual(ids,[r['game_id'] for r in self.fixtures])
        self.assertEqual(len(set(ids)),len(ids))
        bad=set(next(iter(self.labels.values())))-{'game_id'}|{'spread_line','total_line','home_score','away_score'}
        self.assertFalse(bad&set(self.x[0]))
        self.assertEqual(len(self.pred),len({(r['game_id'],r['model']) for r in self.pred}))

    def test_clock_and_availability(self):
        self.assertLessEqual(self.capture['retrieved'],self.capture['data_cutoff'])
        self.assertLessEqual(self.capture['data_cutoff'],self.capture['created'])
        for r in self.capture['predictions']:
            self.assertLess(self.capture['created'],r['cutoff'])
            self.assertNotIn(r['game_id'],self.labels)
        for r in pl.read_parquet(OUT/'lineage.parquet').to_dicts():
            if r['latest']:self.assertLess(r['latest'],r['cutoff'])
        for fold in self.state['folds']:
            y=fold['origin']
            ids=[f['game_id'] for f in self.fixtures if f['season']<y]
            self.assertEqual(uid(ids),fold['training_ids'])
            self.assertLess(max(self.labels[gid]['ended'] for gid in ids),
                min(datetime.fromisoformat(f['cutoff']) for f in self.fixtures if f['season']>=y))
            self.assertLess(fold['max_train_season'],min(y,LOCK))
        self.assertEqual(self.state['fits']['M4']['n'],2476)

    def test_eligible_columns(self):
        for key in self.x[0]:
            self.assertFalse(any(token in key for token in ['coverage','pressure','motion','blitz','ftn','personnel_group','moneyline','score','winner','result']))
        for f in self.state['fits'].values():
            self.assertFalse(any('interaction' in s for s in f['keys']))
        self.assertEqual(pl.read_csv('reports/model_feature_audit.csv').height,182)
        a=pl.read_parquet(OUT/'ablation_games.parquet')
        self.assertLess(a['season'].max(),LOCK)

    def test_train_only_preprocessing_and_replay(self):
        yy=np.array([[self.labels.get(f['game_id'],{}).get(k) for k in ('hs','aws')] for f in self.fixtures],float)
        post=np.array([f['post'] for f in self.fixtures])
        tr=np.array([f['season']<LOCK for f in self.fixtures])
        rows={(r['model'],r['game_id']):r for r in self.pred}
        for m,original in self.state['fits'].items():
            if m=='M1':
                k=['elo_advantage'];x=elo_features(self.fixtures,self.labels,self.state['elo'][str(LOCK)])[:,None]
            elif m=='M0':
                k=['home_field'];x=np.array([[float(f['home_field'])] for f in self.fixtures])
            else:k,x=design(self.x,MODELS[m])
            f=fit(x[tr],yy[tr],post[tr],k,m)
            for key in ['median','mean','std','scores','logistic','tie']:
                np.testing.assert_allclose(f[key],original[key],atol=1e-9)
            for i,v in zip(np.where(~tr)[0],predict(f,x[~tr],post[~tr])):
                r=rows.get((m,self.x[i]['game_id']))
                if r is None:continue
                np.testing.assert_allclose(v,[r[z] for z in ['home_score','away_score','ph','pa','pt']],atol=1e-8)

    def test_elo_future_outcomes(self):
        params=self.state['elo'][str(LOCK)]
        baseline=elo_features(self.fixtures,self.labels,params)
        before=elo_features(self.fixtures,{k:v for k,v in self.labels.items() if int(k[:4])<LOCK},params)
        ix=next(i for i,f in enumerate(self.fixtures) if f['season']==LOCK)
        np.testing.assert_array_equal(baseline[:ix+1],before[:ix+1])

    def test_probabilities_and_intervals(self):
        for r in self.pred:
            self.assertAlmostEqual(r['margin'],r['home_score']-r['away_score'])
            self.assertAlmostEqual(r['total'],r['home_score']+r['away_score'])
            self.assertAlmostEqual(r['ph']+r['pa']+r['pt'],1)
            for k in ['ph','pa','pt']:self.assertTrue(0<=r[k]<=1)
            if r['phase']=='POST':self.assertEqual(0,r['pt'])
            for k in ['home_score','away_score','margin','total']:
                self.assertTrue(r[k+'_low']<=r[k]<=r[k+'_high'])

    def test_website(self):
        self.assertEqual(len(self.web['games']),len(self.capture['predictions']))
        for item,raw in zip(self.web['games'],self.capture['predictions']):
            for key in item:
                if key.endswith('_override'):self.assertEqual(item[key],bool(raw[key]))
                elif isinstance(raw[key],float):self.assertAlmostEqual(item[key],raw[key],places=5)
                else:self.assertEqual(item[key],raw[key])
        for r in self.web['results']:
            subset=[x for x in self.scores if x['model']==r['model'] and x['period']==r['period'] and
                r['phase'] in ('ALL',x['phase']) and r['value'] in ('all',str(x['season']))]
            for key,value in summary(subset).items():
                if key in r:self.assertEqual(value,r[key])
        for model in MODELS:
            arr=json.loads((ROOT.parent/'public/backtests'/(model+'.json')).read_bytes())
            self.assertEqual(arr,[[r['season'],r['week'],r['phase'],r['game_id'],round(r['margin'],3),r['hs']-r['aws'],round(r['total'],3),r['hs']+r['aws']] for r in self.scores if r['model']==model])

    def test_immutable(self):
        for key in self.inputs['objects'].values():
            self.assertEqual(key,digest(ARCH/'objects'/key))
        self.assertEqual(append('predictions',self.capture),self.web['record'])
        self.assertEqual(len(self.web['results']),len(set((r['model'],r['value'],r['period'],r['phase']) for r in self.web['results'])))

    def test_source_versions(self):
        vintage=json.loads((ARCH/'features'/(self.inputs['feature_vintage']+'.json')).read_bytes())
        self.assertEqual(vintage['id'],uid(vintage['files']))
        source_manifest=json.loads((ARCH/'objects'/vintage['files']['reports/imports.json']).read_bytes())
        versions=set()
        for path in (ARCH/'sources').glob('*.json'):
            entry=get('sources',path.stem)
            versions.add((entry['file'],entry['asset'],entry['sha256']))
            self.assertIn('verified_publication',entry)
        for item in source_manifest:
            self.assertIn((item['file'],item['asset'],item['sha256']),versions)
            self.assertEqual(digest(ARCH/'objects'/item['sha256']),item['sha256'])

    def test_override_timestamps(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as tmp:
            path=Path(tmp)/'scenario.json'
            record=dict(as_of='2026-01-01T00:00:00+00:00',source='test',author='fixture',team='SF',game_id='fixture',out=['a'])
            path.write_bytes(encode([record]))
            self.assertEqual(get_overrides(path,'2026-01-02T00:00:00+00:00'),[record])
            with self.assertRaises(ValueError):get_overrides(path,'2025-12-01T00:00:00+00:00')
            path.write_bytes(encode([{**record,'available':['a']}]))
            with self.assertRaises(ValueError):get_overrides(path,'2026-01-02T00:00:00+00:00')

if __name__=='__main__':unittest.main(verbosity=2)
