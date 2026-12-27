import numpy as np
from sklearn.metrics import confusion_matrix,accuracy_score,precision_score,recall_score,f1_score,roc_auc_score,average_precision_score

def metrics(y,p,s=None):
    tn,fp,fn,tp=confusion_matrix(y,p,labels=[0,1]).ravel();div=lambda a,b:float(a/b) if b else None
    return dict(n=len(y),tn=int(tn),fp=int(fp),fn=int(fn),tp=int(tp),accuracy=accuracy_score(y,p),precision=precision_score(y,p,zero_division=0),recall=recall_score(y,p,zero_division=0),f1=f1_score(y,p,zero_division=0),fpr=div(fp,fp+tn),fnr=div(fn,fn+tp),roc_auc=roc_auc_score(y,s) if s is not None and len(np.unique(y))==2 else None,average_precision=average_precision_score(y,s) if s is not None and len(np.unique(y))==2 else None)
