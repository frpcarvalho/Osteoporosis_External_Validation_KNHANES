import pandas as pd, numpy as np, warnings, joblib
warnings.filterwarnings('ignore')
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.metrics import roc_curve, auc, confusion_matrix, roc_auc_score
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
FIG=f"{B}/outputs/figures"
FE=['age','sex','height','weight','bmi','waist','f_pa','calcium','protein','f_smoke','f_alcohol']
ENLAB={'age':'age','sex':'sex','height':'height','weight':'weight','bmi':'BMI','waist':'waist',
       'f_pa':'physical activity','calcium':'calcium','protein':'protein','f_smoke':'smoking','f_alcohol':'alcohol'}
nh=pd.read_csv(f"{B}/data/processed/nhanes_train_v2.csv"); nh=nh[nh.age>=50].dropna(subset=['target'])
kn=pd.read_csv(f"{B}/data/processed/knhanes_val_v2.csv").dropna(subset=['target'])
def anthro(df):
    who=df['target'].astype(int); w15=df['weight'].quantile(.15); ag85=df['age'].quantile(.85)
    return ((who==1)|(df['weight']<=w15)|((df['sex']==2)&(df['age']>=ag85))).astype(int)
models={'WHO-only':'frozen_model_WHO_puro_11feat.joblib','WHO + anthropometric':'frozen_model_WHO_antropometrico_11feat.joblib'}
yfun={'WHO-only':lambda d:d['target'].astype(int).values,'WHO + anthropometric':lambda d:anthro(d).values}
P={}
for name,fn in models.items():
    D=joblib.load(f"{B}/data/processed/{fn}"); mdl,imp=D['model'],D['imputer']
    Xkn=pd.DataFrame(imp.transform(kn[FE]),columns=FE)
    P[name]=dict(ynh=yfun[name](nh),pnh=mdl.meta_.predict_proba(mdl.oof_)[:,1],ykn=yfun[name](kn),pkn=mdl.predict_proba(Xkn)[:,1],mdl=mdl,Xkn=Xkn)

# FIG1 ROC
fig,axes=plt.subplots(1,2,figsize=(11,5))
for ax,name in zip(axes,models):
    d=P[name]
    for lab,y,p,c in [('NHANES (internal)',d['ynh'],d['pnh'],'#1f77b4'),('KNHANES (frozen)',d['ykn'],d['pkn'],'#d62728')]:
        fpr,tpr,_=roc_curve(y,p); ax.plot(fpr,tpr,c,lw=2,label=f"{lab} — AUC {auc(fpr,tpr):.3f}")
    ax.plot([0,1],[0,1],'k--',lw=.8,alpha=.5)
    ax.set_title(f"Target: {name}"); ax.set_xlabel('1 − Specificity'); ax.set_ylabel('Sensitivity')
    ax.legend(loc='lower right',fontsize=9); ax.set_aspect('equal')
fig.suptitle('ROC curves — external validation NHANES → KNHANES (lab-free model, 11 features)',fontsize=12)
fig.tight_layout(); fig.savefig(f"{FIG}/fig1_roc_curves.png",dpi=150,bbox_inches='tight'); plt.close(fig)

# FIG2 confusion
def best_thr(y,p): fpr,tpr,thr=roc_curve(y,p); return thr[(tpr-fpr).argmax()]
fig,axes=plt.subplots(1,2,figsize=(9,4.2))
for ax,name in zip(axes,models):
    d=P[name]; t=best_thr(d['ykn'],d['pkn']); cm=confusion_matrix(d['ykn'],(d['pkn']>=t).astype(int))
    ax.imshow(cm,cmap='Blues')
    for (i,j),v in np.ndenumerate(cm): ax.text(j,i,f"{v}",ha='center',va='center',fontsize=13,color='white' if v>cm.max()/2 else 'black')
    ax.set_xticks([0,1]); ax.set_xticklabels(['Non-OP','OP']); ax.set_yticks([0,1]); ax.set_yticklabels(['Non-OP','OP'])
    ax.set_xlabel('Predicted'); ax.set_ylabel('Actual'); ax.set_title(f"{name}\n(KNHANES frozen, threshold={t:.2f})")
fig.suptitle('Confusion matrices — external KNHANES validation',fontsize=12)
fig.tight_layout(); fig.savefig(f"{FIG}/fig2_confusion_knhanes.png",dpi=150,bbox_inches='tight'); plt.close(fig)

# FIG3 robustness
R=pd.read_csv(f"{B}/outputs/tables/robustness_features.csv")
d=P['WHO-only']; base=roc_auc_score(d['ykn'],d['pkn']); rng=np.random.default_rng(42); perm={}
for f in FE:
    drops=[]
    for _ in range(10):
        Xp=d['Xkn'].copy(); Xp[f]=rng.permutation(Xp[f].values); drops.append(base-roc_auc_score(d['ykn'],d['mdl'].predict_proba(Xp)[:,1]))
    perm[f]=max(np.mean(drops),0)
R['perm']=R['feature'].map(perm); R['en']=R['feature'].map(ENLAB)
def norm(x): x=np.asarray(x,float); return x/x.sum() if x.sum()>0 else x
R=R.sort_values('MI_KN',ascending=True)
fig,ax=plt.subplots(figsize=(10,6)); ypos=np.arange(len(R)); h=0.27
ax.barh(ypos+h,norm(R['model_imp']),h,label='Model importance (impurity)',color='#9467bd')
ax.barh(ypos,    norm(R['MI_KN']),  h,label='Mutual Information (KNHANES)',color='#2ca02c')
ax.barh(ypos-h, norm(R['perm']),   h,label='Permutation importance (KNHANES, external)',color='#d62728')
ax.set_yticks(ypos); ax.set_yticklabels(R['en']); ax.set_xlabel('Importance (normalized)')
ax.set_title('Model importance vs. model-independent measures (MI, permutation)\n— response to the Letter to the Editor')
ax.legend(fontsize=9); fig.tight_layout(); fig.savefig(f"{FIG}/fig3_robustness_panel.png",dpi=150,bbox_inches='tight'); plt.close(fig)
print("Figuras EN regeneradas.")
