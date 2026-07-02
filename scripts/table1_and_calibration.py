import pandas as pd, numpy as np, warnings, joblib
warnings.filterwarnings('ignore')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from sklearn.calibration import calibration_curve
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
nh=pd.read_csv(f"{B}/data/processed/nhanes_train_v2.csv"); nh=nh[nh.age>=50].dropna(subset=['target'])
kn=pd.read_csv(f"{B}/data/processed/knhanes_val_v2.csv").dropna(subset=['target'])
def anthro(df):
    who=df['target'].astype(int); w15=df['weight'].quantile(.15); ag85=df['age'].quantile(.85)
    return ((who==1)|(df['weight']<=w15)|((df['sex']==2)&(df['age']>=ag85))).astype(int)

# ===== TABLE 1 =====
def smd(a,b):  # standardized mean difference
    a,b=a.dropna(),b.dropna()
    return (a.mean()-b.mean())/np.sqrt((a.var()+b.var())/2)
cont=[('age','Age, years'),('height','Height, cm'),('weight','Weight, kg'),('bmi','BMI, kg/m²'),
      ('waist','Waist circumference, cm'),('calcium','Dietary calcium, mg/day'),('protein','Dietary protein, g/day')]
rows=[]
rows.append(['n','%d'%len(nh),'%d'%len(kn),''])
for c,lab in cont:
    rows.append([lab, f"{nh[c].mean():.1f} ± {nh[c].std():.1f}", f"{kn[c].mean():.1f} ± {kn[c].std():.1f}", f"{smd(nh[c],kn[c]):+.2f}"])
# categorical
def pct(df,col,val): 
    s=df[col].dropna(); return 100*(s==val).mean()
rows.append(['Female sex, %', f"{pct(nh,'sex',2):.1f}", f"{pct(kn,'sex',2):.1f}", ''])
rows.append(['Physical activity — vigorous, %', f"{pct(nh,'f_pa',2):.1f}", f"{pct(kn,'f_pa',2):.1f}", ''])
rows.append(['Current smoker, %', f"{pct(nh,'f_smoke',2):.1f}", f"{pct(kn,'f_smoke',2):.1f}", ''])
rows.append(['Alcohol drinker, %', f"{pct(nh,'f_alcohol',1):.1f}", f"{pct(kn,'f_alcohol',1):.1f}", ''])
rows.append(['OP prevalence (WHO-only), %', f"{100*nh['target'].mean():.1f}", f"{100*kn['target'].mean():.1f}", ''])
rows.append(['OP prevalence (WHO+anthropometric), %', f"{100*anthro(nh).mean():.1f}", f"{100*anthro(kn).mean():.1f}", ''])
T=pd.DataFrame(rows,columns=['Characteristic','NHANES (≥50)','KNHANES (≥50)','SMD'])
T.to_csv(f"{B}/outputs/tables/table1_population.csv",index=False)
print(T.to_string(index=False))

# markdown
with open(f"{B}/docs/table1_population.md","w") as f:
    f.write("# Table 1 — Population characteristics (≥50 years)\n\nNHANES 2007–2014 (training) vs KNHANES 2008–2011 (external validation). "
            "Continuous: mean ± SD; SMD = standardized mean difference.\n\n")
    f.write("| Characteristic | NHANES (≥50) | KNHANES (≥50) | SMD |\n|---|---|---|---|\n")
    for r in rows: f.write("| "+" | ".join(map(str,r))+" |\n")

# ===== CALIBRATION FIGURE =====
D=joblib.load(f"{B}/data/processed/frozen_model_WHO_puro_11feat.joblib"); mdl,imp=D['model'],D['imputer']
ynh=nh['target'].astype(int).values; pnh=mdl.meta_.predict_proba(mdl.oof_)[:,1]
Xkn=pd.DataFrame(imp.transform(kn[FE]),columns=FE); ykn=kn['target'].astype(int).values; pkn=mdl.predict_proba(Xkn)[:,1]
fig,ax=plt.subplots(figsize=(6.2,6))
ax.plot([0,1],[0,1],'k--',lw=1,label='Perfect calibration')
for lab,y,p,c in [('NHANES (internal)',ynh,pnh,'#1f77b4'),('KNHANES (frozen)',ykn,pkn,'#d62728')]:
    fr,mp=calibration_curve(y,p,n_bins=10,strategy='quantile')
    ax.plot(mp,fr,'o-',color=c,lw=2,label=lab)
ax.set_xlabel('Mean predicted probability'); ax.set_ylabel('Observed OP frequency')
ax.set_title('Calibration — lab-free model (WHO-only target)\nNHANES vs KNHANES (frozen)')
ax.legend(loc='upper left',fontsize=9); ax.set_aspect('equal'); ax.set_xlim(0,1); ax.set_ylim(0,1)
fig.tight_layout(); fig.savefig(f"{B}/outputs/figures/fig4_calibration.png",dpi=150,bbox_inches='tight'); plt.close(fig)
print("\nTabela 1 + figura de calibração guardadas.")
