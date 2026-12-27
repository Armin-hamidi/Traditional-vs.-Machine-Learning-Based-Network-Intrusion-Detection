"""Run offline fixture or locally supplied UNSW flow CSVs."""
import os
for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[key]='1'
import argparse,json,platform,sys,time,importlib.metadata as md
from pathlib import Path
import numpy as np,pandas as pd,psutil
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier,IsolationForest
from sklearn.inspection import permutation_importance
from xgboost import XGBClassifier
from .data_preprocessing import generate_fixture,prepare_unsw,FEATURES,sha256,MARKER
from .benchmark_resources import measure
from .evaluate_models import metrics
NAMES=['Logistic regression','Decision tree','Random forest','XGBoost','Isolation forest']
def model(name):
    imp=SimpleImputer(strategy='median');seed=42
    if name==NAMES[0]:return make_pipeline(imp,StandardScaler(),LogisticRegression(max_iter=500,class_weight='balanced',random_state=seed))
    if name==NAMES[1]:return make_pipeline(imp,DecisionTreeClassifier(max_depth=8,min_samples_leaf=15,class_weight='balanced',random_state=seed))
    if name==NAMES[2]:return make_pipeline(imp,RandomForestClassifier(n_estimators=80,max_depth=12,min_samples_leaf=5,class_weight='balanced',n_jobs=1,random_state=seed))
    if name==NAMES[3]:return make_pipeline(imp,XGBClassifier(n_estimators=80,max_depth=4,learning_rate=.1,subsample=.9,colsample_bytree=.9,n_jobs=1,random_state=seed,eval_metric='logloss',tree_method='hist'))
    if name==NAMES[4]:return make_pipeline(imp,IsolationForest(n_estimators=80,contamination='auto',n_jobs=1,random_state=seed))
    raise ValueError(name)

def environment():
    cpu='unknown'
    if Path('/proc/cpuinfo').exists():cpu=next((l.split(':',1)[1].strip() for l in Path('/proc/cpuinfo').read_text().splitlines() if l.startswith('model name')),cpu)
    return dict(python=sys.version,platform=platform.platform(),cpu_model=cpu,logical_cpu=os.cpu_count(),affinity=len(psutil.Process().cpu_affinity()) if hasattr(psutil.Process(),'cpu_affinity') else None,visible_ram_mib=psutil.virtual_memory().total/2**20,versions={k:md.version(k) for k in ['numpy','pandas','scikit-learn','xgboost','psutil','matplotlib']},threads=1,seed=42)

def run(df,cols,out,repeat=3,fixture=False,holdout=None):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    train=df[df.split=='train'];val=df[df.split=='validation'];test=df[df.split=='test']
    if holdout:train=train[train.category!=holdout];val=val[val.category!=holdout]
    if holdout and not ((test.category==holdout).any() and (test.label==0).any()):raise ValueError('Held-out category or normal missing')
    if len(train.label.unique())!=2:raise ValueError('Both training classes required')
    assert not set(train.event_id)&set(test.event_id)
    if fixture:assert not set(train.group)&set(test.group)
    used=pd.concat([train,val,test]);used.to_csv(out/'split_manifest.csv',columns=['event_id','split','category','label']+(['group','src_port'] if fixture else []),index=False)
    X=train[cols].to_numpy(dtype=float);y=train.label.to_numpy();V=val[cols].to_numpy(dtype=float);T=test[cols].to_numpy(dtype=float);yt=test.label.to_numpy()
    payloads=[bytes.fromhex(p) for p in test.payload_hex] if fixture else []
    records=[];bench=[];preds=[];cats=[];importance=[]
    for name in NAMES+(['Marker rule'] if fixture else [])+['Always normal']:
        for rep in range(repeat):
            if name in NAMES:
                m=model(name);iso=name==NAMES[4]
                if iso:
                    m,training=measure(lambda:m.fit(X[y==0]));score=lambda a:-m.decision_function(a);threshold=float(np.quantile(score(V[val.label.to_numpy()==0]),.95))
                else:
                    m,training=measure(lambda:m.fit(X,y));score=lambda a:m.predict_proba(a)[:,1];threshold=.5
                predict=lambda:score(T);single=lambda i:score(T[i:i+1])
                if rep==0 and name==NAMES[2]:
                    imp=permutation_importance(m,V,val.label,scoring='f1',n_repeats=3,random_state=42,n_jobs=1);importance=[dict(feature=c,mean=float(v),std=float(s)) for c,v,s in zip(cols,imp.importances_mean,imp.importances_std)]
            elif name=='Marker rule':
                training=None;threshold=.5;predict=lambda:np.array([MARKER in p for p in payloads],dtype=float);single=lambda i:MARKER in payloads[i]
            else:
                training=None;threshold=.5;predict=lambda:np.zeros(len(test));single=lambda i:0
            predict()
            def batches():
                for _ in range(10):s=predict()
                return s
            s,inf=measure(batches);pred=(s>=threshold).astype(int);times=[]
            for i in range(min(100,len(test))):
                start=time.perf_counter_ns();single(i);times.append((time.perf_counter_ns()-start)/1000)
            for phase,stat in [('fit',training),('score',inf)]:
                if stat is not None:bench.append(dict(model=name,repeat=rep,phase=phase,**stat,rows_processed=len(test)*10 if phase=='score' else len(X[y==0]) if name==NAMES[4] else len(X),batch_passes=10 if phase=='score' else 1,throughput_rows_s=len(test)*10/stat['wall_s'] if phase=='score' else None,single_p50_us=float(np.median(times)) if phase=='score' else None,single_p95_us=float(np.quantile(times,.95)) if phase=='score' else None))
            masks={'all':np.ones(len(test),dtype=bool)}
            if holdout:masks.update(seen=test.category.to_numpy()!=holdout,unseen_plus_normal=(test.category.to_numpy()==holdout)|(yt==0))
            for mode,mask in masks.items():records.append(dict(model=name,repeat=rep,scenario=mode,threshold=threshold,**metrics(yt[mask],pred[mask],s[mask] if name in NAMES else None)))
            if rep==0:
                for eid,cat,label,p,sc in zip(test.event_id,test.category,yt,pred,s):preds.append(dict(model=name,event_id=eid,category=cat,label=label,prediction=p,score=sc))
                for cat in sorted(test.category.unique()):
                    mask=test.category.to_numpy()==cat;cats.append(dict(model=name,category=cat,n=int(mask.sum()),positive_rate=float(pred[mask].mean()),correct_rate=float((pred[mask]==yt[mask]).mean())))
        print('Completed',name,flush=True)
    for filename,data in [('metrics.csv',records),('resources.csv',bench),('predictions.csv',preds),('category_metrics.csv',cats),('feature_importance.csv',importance)]:pd.DataFrame(data).to_csv(out/filename,index=False)
    used.groupby(['split','category']).size().rename('count').reset_index().to_csv(out/'distribution.csv',index=False)
    pd.DataFrame(records).groupby(['model','scenario'],sort=False).median(numeric_only=True).drop(columns='repeat').reset_index().to_csv(out/'summary_metrics.csv',index=False)
    pd.DataFrame(bench).groupby(['model','phase'],sort=False).median(numeric_only=True).drop(columns='repeat').reset_index().to_csv(out/'summary_resources.csv',index=False)
    (out/'environment.json').write_text(json.dumps(environment(),indent=2));(out/'run_config.json').write_text(json.dumps(dict(fixture=fixture,holdout=holdout,features=cols,repeats=repeat,seed=42,train=len(train),validation=len(val),test=len(test)),indent=2))

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',default='experiments/results/fixture');p.add_argument('--train');p.add_argument('--test');p.add_argument('--holdout');p.add_argument('--repeat',type=int,default=3);a=p.parse_args();out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    if a.repeat<1:p.error('repeat must be positive')
    if a.train and a.test:
        df,cols,audit=prepare_unsw(a.train,a.test);(out/'data_audit.json').write_text(json.dumps(audit,indent=2));run(df,cols,out,a.repeat,holdout=a.holdout)
    elif not a.train and not a.test:
        df=generate_fixture(out)
        original=len(df); dup=int(df.duplicated(FEATURES).sum()); payload_dup=int(df.duplicated('payload_hex').sum()); missing=int(df[FEATURES].isna().sum().sum())
        # Keep first feature vector in temporal order; remove repeats before fitting or scoring.
        df=df.drop_duplicates(FEATURES,keep='first')
        (out/'data_audit.json').write_text(json.dumps({'fixture_sha256':sha256(out/'fixture.csv'),'pcap_sha256':sha256(out/'fixture.pcap'),'rows_generated':original,'rows_used':len(df),'duplicate_feature_vectors_removed':dup,'duplicate_payloads':payload_dup,'missing_features':missing},indent=2));run(df,FEATURES,out,a.repeat,True,'novel')
    else:p.error('Supply both --train and --test')
if __name__=='__main__':main()
