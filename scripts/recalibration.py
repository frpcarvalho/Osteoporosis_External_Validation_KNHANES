import pandas as pd, numpy as np, warnings, joblib, json
warnings.filterwarnings('ignore')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from sklearn.model_selection import StratifiedKFold
from sklearn.linear_model import LogisticRegression
from sklearn.isotonic import IsotonicRegression
from sklearn.calibration import calibration_curve
from sklearn.metrics import (roc_auc_score, brier_score_loss, accuracy_score,
                             precision_score, recall_score, f1_score, confusion_matrix)
from sklearn.base import BaseEstimator, ClassifierMixin
class Stack(BaseEstimator,ClassifierMixin):
    def __init__(s,n_folds=3,rs=42): s.n_folds=n_folds; s.rs=rs
    def _m(s,X):
        X=np.asarray(X); M=np.zeros((len(X),len(s.fitted_)))
        for i,m in enumerate(s.fitted_): M[:,i]=m.predict_proba(X)[:,1]
        return M
    def predict_proba(s,X): return s.meta_.predict_proba(s._m(X))
import __main__; __main__.Stack=Stack
B="/sessions/pensive-trusting-cray/mnt/BMD/paper/Computers_in_Biology_and_Medicine/KNHANES"
FE=['age','sex','height','weight','bmi','waist','f_pa','calcium','protein','f_smoke','f_alcohol']
kn=pd.read_csv(f"{B}/data/processed/knhanes_val_v2.csv").dropna(subset=['target']).reset_index(drop=True)
D=joblib.load(f"{B}/data/processed/frozen_model_WHO_puro_11feat.joblib"); mdl,imp=D['model'],D['imputer']
X=pd.DataFrame(imp.transform(kn[FE]),columns=FE); y=kn['target'].astype(int).values
p0=mdl.predict_proba(X)[:,1]   # probabilidades frozen
eps=1e-6; logit=np.log(np.clip(p0,eps,1-eps)/(1-np.clip(p0,eps,1-eps)))

# recalibracao OUT-OF-FOLD (5-fold) -> sem otimismo
def oof_recal(method):
    out=np.zeros(len(y)); cv=StratifiedKFold(5,shuffle=True,random_state=42)
    for tr,te in cv.split(p0,y):
        if method=='platt':
            lr=LogisticRegression(); lr.fit(logit[tr].reshape(-1,1),y[tr]); out[te]=lr.predict_proba(logit[te].reshape(-1,1))[:,1]
        else:
            ir=IsotonicRegression(out_of_bounds='clip'); ir.fit(p0[tr],y[tr]); out[te]=ir.transform(p0[te])
    return out
pP=oof_recal('platt'); pI=oof_recal('isotonic')

def calib_slope_intercept(y,p):
    lg=np.log(np.clip(p,eps,1-eps)/(1-np.clip(p,eps,1-eps)))
    lr=LogisticRegression(); lr.fit(lg.reshape(-1,1),y)
    return round(float(lr.coef_[0,0]),3), round(float(lr.intercept_[0]),3)
def metrics(y,p,thr=0.5):
    yp=(p>=thr).astype(int); tn,fp,fn,tp=confusion_matrix(y,yp).ravel()
    return dict(AUC=round(roc_auc_score(y,p),3),Brier=round(brier_score_loss(y,p),4),
        slope=calib_slope_intercept(y,p)[0],intercept=calib_slope_intercept(y,p)[1],
        acc=round(accuracy_score(y,yp),3),sens=round(recall_score(y,yp),3),
        spec=round(tn/(tn+fp),3),prec=round(precision_score(y,yp,zero_division=0),3),f1=round(f1_score(y,yp),3))
R={'frozen (sem recal)':metrics(y,p0),'Platt (recal CV)':metrics(y,pP),'Isotonica (recal CV)':metrics(y,pI)}
print(f"Prevalencia real KNHANES: {100*y.mean():.1f}%\n")
print(f"{'':22s} {'AUC':>6} {'Brier':>7} {'slope':>6} {'interc':>7} {'Acc@.5':>7} {'Sens':>6} {'Spec':>6} {'F1':>6}")
for k,m in R.items():
    print(f"{k:22s} {m['AUC']:>6} {m['Brier']:>7} {m['slope']:>6} {m['intercept']:>7} {m['acc']:>7} {m['sens']:>6} {m['spec']:>6} {m['f1']:>6}")
json.dump(R,open(f"{B}/outputs/tables/recalibration.json","w"),indent=2,ensure_ascii=False)

# figura: calibracao antes vs depois
fig,ax=plt.subplots(figsize=(6.2,6)); ax.plot([0,1],[0,1],'k--',lw=1,label='Perfect calibration')
for lab,p,c in [('Frozen (no recal.)',p0,'#d62728'),('Platt (recal.)',pP,'#1f77b4'),('Isotonic (recal.)',pI,'#2ca02c')]:
    fr,mp=calibration_curve(y,p,n_bins=10,strategy='quantile'); ax.plot(mp,fr,'o-',color=c,lw=2,label=lab)
ax.set_xlabel('Mean predicted probability'); ax.set_ylabel('Observed OP frequency'); ax.set_aspect('equal')
ax.set_xlim(0,1); ax.set_ylim(0,1); ax.set_title('Recalibration on KNHANES (WHO-only)\nfrozen vs Platt vs isotonic'); ax.legend(loc='upper left',fontsize=9)
fig.tight_layout(); fig.savefig(f"{B}/outputs/figures/fig6_recalibration.png",dpi=150,bbox_inches='tight'); plt.close(fig)
print("\nFigura recalibracao guardada.")
