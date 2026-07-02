import pandas as pd, numpy as np, warnings, joblib, json
warnings.filterwarnings('ignore')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from sklearn.metrics import roc_auc_score, roc_curve, auc, confusion_matrix, accuracy_score, precision_score, recall_score, f1_score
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
nh=pd.read_csv(f"{B}/data/processed/nhanes_train_v2.csv"); nh=nh[nh.age>=50].dropna(subset=['target']).reset_index(drop=True)
kn=pd.read_csv(f"{B}/data/processed/knhanes_val_v2.csv").dropna(subset=['target']).reset_index(drop=True)
def anthro(df):
    who=df['target'].astype(int); w15=df['weight'].quantile(.15); ag85=df['age'].quantile(.85)
    return ((who==1)|(df['weight']<=w15)|((df['sex']==2)&(df['age']>=ag85))).astype(int)

# ============ TABELA DE METRICAS FORMAL (do JSON) ============
J=json.load(open(f"{B}/outputs/tables/metrics_11feat_protein.json"))
def row(target,pop,d,thr_label):
    return [target,pop,thr_label,d['acc'],d['sensitivity'],d['specificity'],d['precision'],d['f1']]
rows=[]
for tgt,key in [('WHO-only','WHO_puro'),('WHO + anthropometric','WHO_antropometrico')]:
    j=J[key]
    rows.append([tgt,'NHANES (internal)','—','AUC',j['AUC_nhanes'],'','',''])
    rows.append([tgt,'KNHANES (frozen)','—','AUC',j['AUC_knhanes_frozen'],'','',''])
    rows.append(row(tgt,'KNHANES (frozen)',j['knhanes_frozen_05'],'@0.5'))
    rows.append(row(tgt,'KNHANES (frozen)',j['knhanes_recalibrado'],f"@recal({j['thr_recal']})"))
M=pd.DataFrame(rows,columns=['Target','Cohort','Threshold','Metric/Acc','val/AUC','Sens','Spec','Prec/F1'])
# guardar tabela limpa em markdown
with open(f"{B}/docs/table_metrics.md","w") as f:
    f.write("# Table — Performance of the lab-free model (11 features), by target and cohort\n\n")
    f.write("AUC is threshold-independent. Operating-point metrics shown for KNHANES at the default\n(0.5) and at a Korea-recalibrated threshold (Youden on KNHANES).\n\n")
    f.write("| Target | Cohort | AUC | Threshold | Acc | Sens | Spec | Prec | F1 |\n|---|---|---|---|---|---|---|---|---|\n")
    for tgt,key in [('WHO-only','WHO_puro'),('WHO + anthropometric','WHO_antropometrico')]:
        j=J[key]
        f.write(f"| {tgt} | NHANES (internal) | {j['AUC_nhanes']} | — | — | — | — | — | — |\n")
        f.write(f"| {tgt} | KNHANES (frozen) | {j['AUC_knhanes_frozen']} | 0.5 | {j['knhanes_frozen_05']['acc']} | {j['knhanes_frozen_05']['sensitivity']} | {j['knhanes_frozen_05']['specificity']} | {j['knhanes_frozen_05']['precision']} | {j['knhanes_frozen_05']['f1']} |\n")
        r=j['knhanes_recalibrado']
        f.write(f"| {tgt} | KNHANES (frozen) | {j['AUC_knhanes_frozen']} | recal {j['thr_recal']} | {r['acc']} | {r['sensitivity']} | {r['specificity']} | {r['precision']} | {r['f1']} |\n")
print("Tabela de metricas guardada (docs/table_metrics.md)")

# ============ ANALISE POR SEXO (WHO puro) ============
D=joblib.load(f"{B}/data/processed/frozen_model_WHO_puro_11feat.joblib"); mdl,imp=D['model'],D['imputer']
ynh=nh['target'].astype(int).values; pnh=mdl.meta_.predict_proba(mdl.oof_)[:,1]
Xkn=pd.DataFrame(imp.transform(kn[FE]),columns=FE); ykn=kn['target'].astype(int).values; pkn=mdl.predict_proba(Xkn)[:,1]
def auc_sex(df,y,p,sx): 
    m=(df['sex'].values==sx); return roc_auc_score(y[m],p[m]), int(m.sum()), 100*y[m].mean()
sexrows=[]
for lbl,sx in [('Women',2),('Men',1)]:
    a_nh=auc_sex(nh,ynh,pnh,sx); a_kn=auc_sex(kn,ykn,pkn,sx)
    sexrows.append([lbl, a_nh[1], f"{a_nh[2]:.1f}", round(a_nh[0],3), a_kn[1], f"{a_kn[2]:.1f}", round(a_kn[0],3)])
S=pd.DataFrame(sexrows,columns=['Sex','n NHANES','OP% NH','AUC NHANES','n KNHANES','OP% KN','AUC KNHANES (frozen)'])
print("\n=== AUC por sexo (WHO puro) ==="); print(S.to_string(index=False))
S.to_csv(f"{B}/outputs/tables/auc_by_sex.csv",index=False)
with open(f"{B}/docs/table_auc_by_sex.md","w") as f:
    f.write("# Table — Discrimination (ROC-AUC) by sex, WHO-only target, lab-free model\n\n")
    f.write("| Sex | n (NH) | OP% NH | AUC NHANES | n (KN) | OP% KN | AUC KNHANES (frozen) |\n|---|---|---|---|---|---|---|\n")
    for r in sexrows: f.write("| "+" | ".join(map(str,r))+" |\n")

# figura ROC por sexo (KNHANES frozen)
fig,ax=plt.subplots(figsize=(6,6)); ax.plot([0,1],[0,1],'k--',lw=.8,alpha=.5)
for lbl,sx,c in [('Women',2,'#d62728'),('Men',1,'#1f77b4')]:
    m=(kn['sex'].values==sx); fpr,tpr,_=roc_curve(ykn[m],pkn[m]); ax.plot(fpr,tpr,c,lw=2,label=f"{lbl} — AUC {auc(fpr,tpr):.3f}")
ax.set_xlabel('1 − Specificity'); ax.set_ylabel('Sensitivity'); ax.set_aspect('equal')
ax.set_title('ROC by sex — KNHANES external validation (frozen, WHO-only)'); ax.legend(loc='lower right')
fig.tight_layout(); fig.savefig(f"{B}/outputs/figures/fig5_roc_by_sex.png",dpi=150,bbox_inches='tight'); plt.close(fig)
print("Figura ROC por sexo guardada.")
