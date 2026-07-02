import pandas as pd, numpy as np, warnings, joblib, json, sys, time
warnings.filterwarnings('ignore')
from sklearn.base import BaseEstimator, ClassifierMixin, clone
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import KFold
from sklearn.impute import KNNImputer
from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score,
                             roc_auc_score, confusion_matrix)
from imblearn.over_sampling import SMOTE
from xgboost import XGBClassifier
from lightgbm import LGBMClassifier

BASE="/sessions/pensive-trusting-cray/mnt/BMD/paper/Computers_in_Biology_and_Medicine/KNHANES"
LOG=open(f"{BASE}/outputs/train_progress.log","w")
def log(*a):
    print(*a); print(*a,file=LOG,flush=True)

FEATS=['age','sex','height','weight','bmi','armc','waist','f_pa','calcium','f_smoke','f_alcohol']

class StackingEnsembleCV(BaseEstimator, ClassifierMixin):
    def __init__(self, n_folds=3, random_state=42):
        self.n_folds=n_folds; self.random_state=random_state
    def _make(self):
        return [('gb',GradientBoostingClassifier(n_estimators=170,learning_rate=0.15,min_samples_split=5,min_samples_leaf=5,random_state=42)),
                ('rf',RandomForestClassifier(n_estimators=200,max_depth=10,min_samples_split=4,min_samples_leaf=4,random_state=42,n_jobs=-1)),
                ('xgb',XGBClassifier(n_estimators=150,learning_rate=0.12,max_depth=6,random_state=42,eval_metric='logloss',verbosity=0,n_jobs=-1)),
                ('lgbm',LGBMClassifier(n_estimators=150,learning_rate=0.12,max_depth=6,random_state=42,verbose=-1,n_jobs=-1))]
    def fit(self,X,y):
        X=np.asarray(X); y=np.asarray(y).astype(int)
        self.models_=self._make()
        self.meta_=LogisticRegression(C=0.5,max_iter=800,penalty='l2',random_state=42)
        cv=KFold(self.n_folds,shuffle=True,random_state=self.random_state)
        self.oof_=np.zeros((len(X),len(self.models_)))
        for i,(nm,mdl) in enumerate(self.models_):
            t=time.time()
            for tr,va in cv.split(X):
                Xr,yr=SMOTE(random_state=42).fit_resample(X[tr],y[tr])
                m=clone(mdl); m.fit(Xr,yr); self.oof_[va,i]=m.predict_proba(X[va])[:,1]
            log(f"  OOF {nm} feito ({time.time()-t:.0f}s)")
        self.meta_.fit(self.oof_,y)
        Xr,yr=SMOTE(random_state=42).fit_resample(X,y)
        self.fitted_=[clone(m) for _,m in self.models_]
        for (nm,_),m in zip(self.models_,self.fitted_):
            t=time.time(); m.fit(Xr,yr); log(f"  refit {nm} ({time.time()-t:.0f}s)")
        self.y_train_=y
        return self
    def _meta(self,X):
        X=np.asarray(X); M=np.zeros((len(X),len(self.fitted_)))
        for i,m in enumerate(self.fitted_): M[:,i]=m.predict_proba(X)[:,1]
        return M
    def predict_proba(self,X): return self.meta_.predict_proba(self._meta(X))
    def predict(self,X): return self.meta_.predict(self._meta(X))

def metrics(y,yp,proba,nome):
    r=dict(n=int(len(y)),op_pct=round(100*float(np.mean(y)),1),
           acc=round(accuracy_score(y,yp),3),precision=round(precision_score(y,yp),3),
           recall=round(recall_score(y,yp),3),f1=round(f1_score(y,yp),3),
           roc_auc=round(roc_auc_score(y,proba),3),
           confusion=confusion_matrix(y,yp).tolist())
    log(f"\n=== {nome} ===  n={r['n']} OP={r['op_pct']}%")
    log(f" Acc={r['acc']} Prec={r['precision']} Rec={r['recall']} F1={r['f1']} AUC={r['roc_auc']}")
    log(f" Confusao [tn fp/fn tp]: {r['confusion']}")
    return r

t0=time.time()
nh=pd.read_csv(f"{BASE}/data/processed/nhanes_train_12feat.csv")
nh=nh[nh.age>=50].dropna(subset=['target']).copy()
imp=KNNImputer(n_neighbors=5).fit(nh[FEATS])
Xnh=pd.DataFrame(imp.transform(nh[FEATS]),columns=FEATS); ynh=nh['target'].astype(int).values
log(f"NHANES treino >=50: n={len(Xnh)} OP={ynh.mean()*100:.1f}%  | a treinar...")
final=StackingEnsembleCV().fit(Xnh,ynh)

# metricas internas via OOF
oof_proba=final.meta_.predict_proba(final.oof_)[:,1]
oof_pred=final.meta_.predict(final.oof_)
res_int=metrics(ynh,oof_pred,oof_proba,"NHANES interno (out-of-fold)")

joblib.dump({'model':final,'imputer':imp,'feats':FEATS},f"{BASE}/data/processed/frozen_model.joblib")

kn=pd.read_csv(f"{BASE}/data/processed/knhanes_val_12feat.csv").dropna(subset=['target']).copy()
Xkn=pd.DataFrame(imp.transform(kn[FEATS]),columns=FEATS); ykn=kn['target'].astype(int).values
res_ext=metrics(ykn,final.predict(Xkn),final.predict_proba(Xkn)[:,1],"VALIDACAO EXTERNA KNHANES (frozen)")

json.dump({'features':FEATS,'interno_nhanes':res_int,'externo_knhanes':res_ext},
          open(f"{BASE}/outputs/tables/metrics_frozen.json","w"),indent=2)
log(f"\nTUDO FEITO em {time.time()-t0:.0f}s. Modelo + metricas guardados.")
