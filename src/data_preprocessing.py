"""Offline harmless UDP fixtures; no sockets are opened or traffic transmitted."""
import hashlib, struct, socket
from pathlib import Path
import numpy as np
import pandas as pd
MARKER=b'LAB_REVIEW'
FEATURES=['payload_length','entropy','digit_fraction','space_fraction','unique_fraction','uppercase_fraction']
def features(payload):
    a=np.frombuffer(payload,dtype=np.uint8);p=np.bincount(a,minlength=256)/len(a);p=p[p>0]
    return [len(a),float(-np.sum(p*np.log2(p))),float(np.mean((a>=48)&(a<=57))),float(np.mean(a==32)),float(len(p)/len(a)),float(np.mean((a>=65)&(a<=90)))]
def checksum(data):
    if len(data)%2:data+=b'\0'
    s=sum(struct.unpack('!%dH'%(len(data)//2),data))
    while s>>16:s=(s&65535)+(s>>16)
    return (~s)&65535

def frame(payload,port):
    ip=struct.pack('!BBHHHBBH4s4s',0x45,0,28+len(payload),port,0,64,17,0,socket.inet_aton('192.0.2.10'),socket.inet_aton('192.0.2.20'))
    ip=ip[:10]+struct.pack('!H',checksum(ip))+ip[12:]
    return bytes.fromhex('0200000000020200000000010800')+ip+struct.pack('!HHHH',port,9000,8+len(payload),0)+payload

def generate_fixture(out,seed=42):
    out=Path(out);out.mkdir(parents=True,exist_ok=True);rng=np.random.default_rng(seed);rows=[]
    alphabet=np.array(list(b'abcdefghijklmnopqrstuvwxyz ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'))
    with (out/'fixture.pcap').open('wb') as f:
        f.write(struct.pack('<IHHIIII',0xa1b2c3d4,2,4,0,0,65535,1))
        for g in range(60):
            split='train' if g<36 else 'validation' if g<48 else 'test';shift=rng.normal(0,18)
            cats=['normal','marked','bulk','novel'] if split=='test' else ['normal','marked','bulk'];probs=[.70,.12,.10,.08] if split=='test' else [.76,.13,.11]
            for j in range(150):
                cat=rng.choice(cats,p=probs);idx=len(rows);port=20000+idx
                n=int(np.clip(rng.normal({'normal':130,'marked':165,'bulk':235,'novel':145}[cat]+shift,60),30,500))
                w=np.ones(len(alphabet));w[alphabet==32]=8
                if cat=='bulk':w[(alphabet>=48)&(alphabet<=57)]*=3
                if cat=='novel':w[(alphabet>=65)&(alphabet<=90)]*=3
                payload=bytes(rng.choice(alphabet,size=n,p=w/w.sum()).astype(np.uint8))
                if rng.random()<{'normal':.035,'marked':.85,'bulk':.12,'novel':0}[cat]:
                    pos=n//2;payload=payload[:pos]+MARKER+payload[pos+len(MARKER):]
                packet=frame(payload,port);f.write(struct.pack('<IIII',1700000000+g*60,j*1000,len(packet),len(packet)));f.write(packet)
                rows.append(dict(event_id=idx,group=g,split=split,category=cat,label=int(cat!='normal'),src_port=port,marker=int(MARKER in payload),payload_hex=payload.hex(),**dict(zip(FEATURES,features(payload)))))
    df=pd.DataFrame(rows);df.to_csv(out/'fixture.csv',index=False);return df

def sha256(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()

def prepare_unsw(train_path,test_path,seed=42):
    """Keep official split; drop overlapping numeric feature vectors."""
    a,b=(pd.read_csv(p,low_memory=False) for p in [train_path,test_path])
    for d in [a,b]:
        d.columns=d.columns.str.strip();d['category']=d['attack_cat'].fillna('unknown').str.strip();d['label']=pd.to_numeric(d['label'],errors='raise').astype(int)
        if not set(d.label.unique())<={0,1}:raise ValueError('Nonbinary labels')
    excluded={'id','label','attack_cat','category','srcip','dstip','sport','dsport','stime','ltime'}
    cols=[c for c in a.select_dtypes(include='number').columns if c in b.select_dtypes(include='number').columns and c.lower() not in excluded]
    if not cols:raise ValueError('No common numeric features')
    audit={'train_input':len(a),'test_input':len(b),'features':cols,'sha256_train':sha256(train_path),'sha256_test':sha256(test_path)}
    for name,d in [('train',a),('test',b)]:
        d[cols]=d[cols].replace([np.inf,-np.inf],np.nan);audit[name+'_missing_cells']=int(d[cols].isna().sum().sum());d['_hash']=pd.util.hash_pandas_object(d[cols],index=False).values
    for name,d in [('train',a),('test',b)]:
        conflict=set(d.groupby('_hash')[['label','category']].nunique().max(axis=1).loc[lambda s:s>1].index);audit[name+'_conflicts']=len(conflict)
        d=d[~d._hash.isin(conflict)].drop_duplicates('_hash')
        if name=='train':a=d
        else:b=d
    b=b[~b._hash.isin(a._hash)];audit.update(train_clean=len(a),test_clean=len(b))
    def cap(d,n):
        if len(d)<=n:return d.copy()
        return pd.concat([v.sample(n=min(len(v),max(1,int(n*len(v)/len(d)))),random_state=seed) for _,v in d.groupby('category')]).sample(frac=1,random_state=seed)
    a,b=cap(a,60000),cap(b,40000)
    from sklearn.model_selection import train_test_split
    a,v=train_test_split(a,test_size=.2,random_state=seed,stratify=a.label)
    for d,s in [(a,'train'),(v,'validation'),(b,'test')]:d['split']=s
    df=pd.concat([a,v,b],ignore_index=True);df['event_id']=np.arange(len(df));return df,cols,audit
