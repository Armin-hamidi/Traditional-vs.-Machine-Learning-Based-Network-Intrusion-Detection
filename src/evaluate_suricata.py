"""Score offline Suricata EVE alerts for the generated fixture only."""
import argparse,json
from pathlib import Path
import pandas as pd
from .evaluate_models import metrics

def evaluate(eve,manifest,out):
    d=pd.read_csv(manifest);d=d[d.split=='test'].copy();ports=set();alerts=0
    with open(eve) as f:
        for line in f:
            e=json.loads(line)
            if e.get('event_type')=='alert' and e.get('alert',{}).get('signature_id')==1000001 and e.get('src_ip')=='192.0.2.10' and e.get('dest_ip')=='192.0.2.20' and e.get('dest_port')==9000:
                alerts+=1;ports.add(e['src_port'])
    d['prediction']=d.src_port.isin(ports).astype(int);out=Path(out);out.mkdir(parents=True,exist_ok=True);d.to_csv(out/'predictions.csv',index=False)
    rows=[]
    for scenario,z in [('all',d),('seen',d[d.category!='novel']),('unseen_plus_normal',d[(d.category=='novel')|(d.label==0)])]:rows.append(dict(scenario=scenario,**metrics(z.label,z.prediction)))
    pd.DataFrame(rows).to_csv(out/'metrics.csv',index=False)
    (out/'alert_audit.json').write_text(json.dumps(dict(alert_records=alerts,unique_alert_ports=len(ports),matched_test_ports=int(d.prediction.sum())),indent=2));return rows
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--eve',required=True);p.add_argument('--manifest',default='experiments/results/fixture/split_manifest.csv');p.add_argument('--out',required=True);a=p.parse_args();print(evaluate(a.eve,a.manifest,a.out))
