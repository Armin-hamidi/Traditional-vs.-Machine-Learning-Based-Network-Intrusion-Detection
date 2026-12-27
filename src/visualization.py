"""Render measured results only; no estimated points."""
import argparse
from pathlib import Path
import pandas as pd,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.metrics import roc_curve,precision_recall_curve

def draw(results,output):
    r=Path(results);out=Path(output);out.mkdir(parents=True,exist_ok=True)
    m=pd.read_csv(r/'summary_metrics.csv');m=m[m.scenario=='all'].set_index('model');b=pd.read_csv(r/'summary_resources.csv');p=pd.read_csv(r/'predictions.csv');c=pd.read_csv(r/'category_metrics.csv');d=pd.read_csv(r/'distribution.csv');i=pd.read_csv(r/'feature_importance.csv')
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':120})
    scope='Controlled UDP fixture' if (r/'fixture.pcap').exists() else 'UNSW-NB15 flow subset'
    def save(fig,name,title):
        fig.suptitle(title+' | '+scope,fontsize=12,fontweight='bold');fig.tight_layout(rect=(0,0,1,.94));fig.savefig(out/(name+'.png'),dpi=300,bbox_inches='tight');plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,4));d.pivot(index='split',columns='category',values='count').fillna(0).reindex(['train','validation','test']).plot.bar(stacked=True,ax=ax);ax.set(ylabel='Events',xlabel='Partition');ax.tick_params(axis='x',rotation=0);save(fig,'01_distribution','Class distribution')
    fig,ax=plt.subplots(figsize=(9,4.7));m[['accuracy','precision','recall','f1']].plot.bar(ax=ax);ax.set(ylabel='Score (0–1)',xlabel='',ylim=(0,1));ax.tick_params(axis='x',rotation=25);save(fig,'02_detection','Detection metrics')
    fig,ax=plt.subplots(figsize=(8,4.5));m[['fpr','fnr']].plot.bar(ax=ax);ax.set(ylabel='Rate (0–1)',xlabel='',ylim=(0,1));ax.tick_params(axis='x',rotation=25);save(fig,'03_errors','False positive and false negative rates')
    fig,ax=plt.subplots(figsize=(9,4.7));c.pivot(index='model',columns='category',values='positive_rate').reindex(m.index).plot.bar(ax=ax);ax.set(ylabel='Fraction flagged',xlabel='',ylim=(0,1));ax.tick_params(axis='x',rotation=25);save(fig,'04_categories','Category-level alert rates')
    fig,ax=plt.subplots(figsize=(9,5));z=m[['tn','fp','fn','tp']].to_numpy();im=ax.imshow(z,aspect='auto',cmap='Blues');ax.set_xticks(range(4),['TN','FP','FN','TP']);ax.set_yticks(range(len(m)),m.index);ax.set_xlabel('Confusion-matrix cell');
    for row in range(len(z)):
        for col in range(4):ax.text(col,row,str(int(z[row,col])),ha='center',va='center',color='white' if z[row,col]>700 else 'black')
    fig.colorbar(im,ax=ax,label='Events');save(fig,'05_confusion','Confusion matrix counts')
    for typ in ['roc','pr']:
        fig,ax=plt.subplots(figsize=(7,4.7))
        for name,g in p.groupby('model',sort=False):
            if name not in m.index or pd.isna(m.loc[name,'roc_auc']):continue
            if typ=='roc':x,y,_=roc_curve(g.label,g.score);lab=f'{name} ({m.loc[name,"roc_auc"]:.3f})'
            else:y,x,_=precision_recall_curve(g.label,g.score);lab=f'{name} ({m.loc[name,"average_precision"]:.3f})'
            ax.plot(x,y,label=lab)
        if typ=='roc':ax.plot([0,1],[0,1],'--',color='gray');ax.set(xlabel='False positive rate',ylabel='True positive rate')
        else:ax.axhline(p[p.model==p.model.iloc[0]].label.mean(),ls='--',color='gray');ax.set(xlabel='Recall',ylabel='Precision')
        ax.legend(fontsize=8);ax.set(xlim=(0,1),ylim=(0,1.03));save(fig,'06_roc' if typ=='roc' else '07_pr','ROC curves (AUC)' if typ=='roc' else 'Precision–recall curves (AP)')
    for filename,title,col,phase,unit,log in [('08_training','Model fitting time','wall_s','fit','Seconds',False),('09_throughput','Batch scoring throughput','throughput_rows_s','score','Events/second',True),('10_latency','Single-event scoring latency (p95)','single_p95_us','score','Microseconds',True),('11_cpu','Process CPU time (10 scoring batches)','cpu_s','score','CPU seconds',True),('12_ram','Sampled peak process RSS during fitting','rss_peak_mib','fit','MiB',False)]:
        fig,ax=plt.subplots(figsize=(8,4));z=b[b.phase==phase].set_index('model');z=z.drop(index='Always normal',errors='ignore');z[col].plot.barh(ax=ax,logx=log);ax.set(xlabel=unit,ylabel='');ax.invert_yaxis();save(fig,filename,title)
    if not i.empty:
        fig,ax=plt.subplots(figsize=(8,4));i.set_index('feature')['mean'].sort_values().plot.barh(ax=ax);ax.set(xlabel='Mean validation F1 decrease',ylabel='');save(fig,'13_importance','Random forest permutation importance')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--results',default='experiments/results/fixture');p.add_argument('--output',default='figures');a=p.parse_args();draw(a.results,a.output)
