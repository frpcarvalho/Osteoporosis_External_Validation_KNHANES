import pandas as pd, numpy as np, warnings, joblib, json, time
warnings.filterwarnings('ignore')
from sklearn.base import BaseEstimator, ClassifierMixin, clone
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import KFold
from sklearn.impute import KNNImputer
from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score,
                             roc_auc_score, confusion_matrix, roc_curve)
from imblearn.over_sampling import SMOTE
from xgboost import XGBClassifier
from lightgbm import LGBMClassifier

B="/sessions/pensive-trusting-cray/mnt/BMD/paper/Computers_in_Biology_and_Medicine/KNHANES"
LOG=open(f"{B}/outputs/two_targets_progress.log","w")
def log(*a): print(*a); print(*a,file=LOG,flush=True)
FE=['age','sex','height','weight','bmi','waist','f_pa','calcium','f_smoke','f_alcohol']  # 10: sem armc (ausente no KNHANES)

class StackingEnsembleCV(BaseEstimator, ClassifierMixin):
    def __init__(self,n_folds=3,random_state=42): self.n_folds=n_folds; self.random_state=random_state
    def _mk(self):
        return [('gb',GradientBoostingClassifier(n_estimators=170,learning_rate=0.15,min_samples_split=5,min_samples_leaf=5,random_state=42)),
                ('rf',RandomForestClassifier(n_estimators=200,max_depth=10,min_samples_split=4,min_samples_leaf=4,random_state=42,n_jobs=-1)),
                ('xgb',XGBClassifier(n_estimators=150,learning_rate=0.12,max_depth=6,random_state=42,eval_metric='logloss',verbosity=0,n_jobs=-1)),
                ('lgbm',LGBMClassifier(n_estimators=150,learning_rate=0.12,max_depth=6,random_state=42,verbose=-1,n_jobs=-1))]
    def fit(self,X,y):
        X=np.asarray(X); y=np.asarray(y).astype(int); self.models_=self._mk()
        self.meta_=LogisticRegression(C=0.5,max_iter=800,penalty='l2',random_state=42)
        cv=KFold(self.n_folds,shuffle=True,random_state=self.random_state)
        self.oof_=np.zeros((len(X),len(self.models_)))
        for i,(nm,mdl) in enumerate(self.models_):
            for tr,va in cv.split(X):
                Xr,yr=SMOTE(random_state=42).fit_resample(X[tr],y[tr])
                m=clone(mdl); m.fit(Xr,yr); self.oof_[va,i]=m.predict_proba(X[va])[:,1]
        self.meta_.fit(self.oof_,y)
        Xr,yr=SMOTE(random_state=42).fit_resample(X,y)
        self.fitted_=[clone(m) for _,m in self.models_]
        for m in self.fitted_: m.fit(Xr,yr)
        return self
    def _meta(self,X):
        X=np.asarray(X); M=np.zeros((len(X),len(self.fitted_)))
        for i,m in enumerate(self.fitted_): M[:,i]=m.predict_proba(X)[:,1]
        return M
    def predict_proba(self,X): return self.meta_.predict_proba(self._meta(X))

def anthro_target(df):
    who=df['target'].astype(int)
    w15=df['weight'].quantile(.15); ag85=df['age'].quantile(.85)
    extra=(df['weight']<=w15)|((df['sex']==2)&(df['age']>=ag85))  # sem armc (ausente no KNHANES)
    return ((who==1)|extra).astype(int)

def op(y,p,thr):
    yp=(p>=thr).astype(int); tn,fp,fn,tp=confusion_matrix(y,yp).ravel()
    return dict(acc=round(accuracy_score(y,yp),3),precision=round(precision_score(y,yp,zero_division=0),3),
                sensitivity=round(recall_score(y,yp),3),specificity=round(tn/(tn+fp),3),
                f1=round(f1_score(y,yp),3),confusion=[int(tn),int(fp),int(fn),int(tp)])

nh=pd.read_csv(f"{B}/data/processed/nhanes_train_12feat.csv"); nh=nh[nh.age>=50].dropna(subset=['target']).copy()
kn=pd.read_csv(f"{B}/data/processed/knhanes_val_12feat.csv").dropna(subset=['target']).copy()
imp=KNNImputer(n_neighbors=5).fit(nh[FE])
Xnh=pd.DataFrame(imp.transform(nh[FE]),columns=FE)
Xkn=pd.DataFrame(imp.transform(kn[FE]),columns=FE)

results={}
for name,yfun in [('WHO_puro',lambda d:d['target'].astype(int)),
                  ('WHO_antropometrico',anthro_target)]:
    t=time.time()
    ynh=yfun(nh).values; ykn=yfun(kn).values
    log(f"\n### Alvo {name}: NHANES OP={100*ynh.mean():.1f}%  KNHANES OP={100*ykn.mean():.1f}%  | a treinar...")
    mdl=StackingEnsembleCV().fit(Xnh,ynh)
    pnh=mdl.meta_.predict_proba(mdl.oof_)[:,1]
    pkn=mdl.predict_proba(Xkn)[:,1]
    auc_nh=round(roc_auc_score(ynh,pnh),3); auc_kn=round(roc_auc_score(ykn,pkn),3)
    fpr,tpr,thr=roc_curve(ynh,pnh); t_you=float(thr[(tpr-fpr).argmax()])
    fk,tk,thk=roc_curve(ykn,pkn); t_kn=float(thk[(tk-fk).argmax()])
    results[name]=dict(
        n_nhanes=int(len(ynh)),op_nhanes=round(100*ynh.mean(),1),
        n_knhanes=int(len(ykn)),op_knhanes=round(100*ykn.mean(),1),
        AUC_nhanes_interno=auc_nh, AUC_knhanes_frozen=auc_kn,
        nhanes_interno_at05=op(ynh,pnh,0.5),
        knhanes_frozen_at05=op(ykn,pkn,0.5),
        knhanes_frozen_youdenNHANES=op(ykn,pkn,t_you),
        knhanes_recalibrado=op(ykn,pkn,t_kn),
        thr_youden_nhanes=round(t_you,3), thr_recal_knhanes=round(t_kn,3))
    joblib.dump({'model':mdl,'imputer':imp,'feats':FE},f"{B}/data/processed/frozen_model_{name}.joblib")
    log(f"   AUC NHANES={auc_nh}  AUC KNHANES(frozen)={auc_kn}  ({time.time()-t:.0f}s)")

json.dump(results,open(f"{B}/outputs/tables/metrics_two_targets.json","w"),indent=2)
log("\nGUARDADO metrics_two_targets.json — DONE")
