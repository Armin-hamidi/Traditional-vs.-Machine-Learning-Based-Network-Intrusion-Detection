import unittest,tempfile,struct,json
from pathlib import Path
import pandas as pd,numpy as np
from src.data_preprocessing import FEATURES,checksum,frame,prepare_unsw,MARKER
from src.evaluate_models import metrics
from src.evaluate_suricata import evaluate
R=Path('experiments/results/fixture')
class TestPipeline(unittest.TestCase):
    def test_metrics(self):
        m=metrics([0,0,1,1],[0,1,0,1]);self.assertEqual((m['tn'],m['fp'],m['fn'],m['tp']),(1,1,1,1));self.assertEqual(m['f1'],.5)
    def test_frame(self):
        f=frame(b'hello',20000);self.assertEqual(checksum(f[14:34]),0);self.assertEqual(f[42:],b'hello')
    def test_fixture_integrity(self):
        d=pd.read_csv(R/'fixture.csv');m=pd.read_csv(R/'split_manifest.csv');self.assertEqual(len(d),9000);self.assertEqual(len(m),8989);self.assertEqual(m.groupby('group').split.nunique().max(),1);self.assertNotIn('novel',set(m[m.split!='test'].category));self.assertFalse(d[d.event_id.isin(m.event_id)].duplicated(FEATURES).any())
        with (R/'fixture.pcap').open('rb') as f:
            self.assertEqual(f.read(24)[:4],bytes.fromhex('d4c3b2a1'))
            for row in d.itertuples():
                h=f.read(16);_,_,n,_=struct.unpack('<IIII',h);packet=f.read(n);self.assertEqual(packet[42:].hex(),row.payload_hex);self.assertEqual(struct.unpack('!H',packet[34:36])[0],row.src_port)
            self.assertEqual(f.read(),b'')
    def test_prediction_counts(self):
        p=pd.read_csv(R/'predictions.csv');s=pd.read_csv(R/'summary_metrics.csv');s=s[s.scenario=='all']
        for row in s.itertuples():
            d=p[p.model==row.model];self.assertEqual(len(d),row.n);self.assertAlmostEqual(metrics(d.label,d.prediction)['f1'],row.f1)
    def test_eve_parser_mock_only(self):
        with tempfile.TemporaryDirectory() as t:
            t=Path(t);p=t/'eve.json';d=pd.read_csv(R/'fixture.csv');d=d[d.marker==1]
            p.write_text('\n'.join(json.dumps(dict(event_type='alert',alert={'signature_id':1000001},src_ip='192.0.2.10',dest_ip='192.0.2.20',dest_port=9000,src_port=int(port))) for port in d.src_port))
            rows=evaluate(p,R/'split_manifest.csv',t/'scored');m=pd.read_csv(R/'summary_metrics.csv');self.assertAlmostEqual(rows[0]['f1'],m[(m.model=='Marker rule')&(m.scenario=='all')].f1.iloc[0])
    def test_unsw_loader_mock_only(self):
        with tempfile.TemporaryDirectory() as t:
            t=Path(t);a=pd.DataFrame({'id':range(40),'dur':range(40),'attack_cat':['Normal','Generic']*20,'label':[0,1]*20});b=a.copy();b['dur']+=30;a.to_csv(t/'a.csv',index=False);b.to_csv(t/'b.csv',index=False);d,cols,audit=prepare_unsw(t/'a.csv',t/'b.csv');self.assertEqual(cols,['dur']);self.assertEqual(audit['test_clean'],30);self.assertEqual(d.dur.nunique(),len(d))
if __name__=='__main__':unittest.main()
