import pandas as pd, numpy as np, warnings, joblib, json
warnings.filterwarnings('ignore')
from scipy.stats import spearmanr, kendalltau
from sklearn.feature_selection import mutual_info_classif
from sklearn.impute import KNNImputer
from sklearn.base import BaseEstimator, ClassifierMixin
class Stack(BaseEstimator,ClassifierMixin):  # p/ joblib load
    def __init__(s,n_folds=3,rs=42): s.n_folds=n_folds; s.rs=rs
import __main__; __main__.Stack=Stack
B="/sessions/pensive-trusting-cray/mnt/BMD/paper/Computers_in_Biology_and_Medicine/KNHANES"
FE=['age','sex','height','weight','bmi','waist','f_pa','calcium','protein','f_smoke','f_alcohol']
LBL={'age':'idade','sex':'sexo','height':'altura','weight':'peso','bmi':'IMC','waist':'cintura',
     'f_pa':'atividade fisica','calcium':'calcio','protein':'proteina','f_smoke':'tabaco','f_alcohol':'alcool'}

def stats_pop(df):
    X=pd.DataFrame(KNNImputer(n_neighbors=5).fit_transform(df[FE]),columns=FE)
    y=df['target'].astype(int).values
    mi=mutual_info_classif(X,y,random_state=42)
    rows=[]
    for i,f in enumerate(FE):
        rho,_=spearmanr(X[f],y); tau,_=kendalltau(X[f],y)
        rows.append(dict(feature=f,desc=LBL[f],spearman=round(rho,3),kendall=round(tau,3),MI=round(mi[i],4)))
    return pd.DataFrame(rows), X

# dados
nh=pd.read_csv(f"{B}/data/processed/nhanes_train_v2.csv"); nh=nh[nh.age>=50].dropna(subset=['target'])
kn=pd.read_csv(f"{B}/data/processed/knhanes_val_v2.csv").dropna(subset=['target'])
Snh,Xnh=stats_pop(nh); Skn,Xkn=stats_pop(kn)

# importancia do modelo (frozen WHO puro) = media das feature_importances_ dos 4 base models
M=joblib.load(f"{B}/data/processed/frozen_model_WHO_puro_11feat.joblib")['model']
imps=np.mean([m.feature_importances_/m.feature_importances_.sum() for m in M.fitted_],axis=0)
modimp=pd.DataFrame({'feature':FE,'model_imp':np.round(imps,4)})

# juntar
T=Snh.merge(Skn,on=['feature','desc'],suffixes=('_NH','_KN')).merge(modimp,on='feature')
T=T.sort_values('model_imp',ascending=False)
T.to_csv(f"{B}/outputs/tables/robustness_features.csv",index=False)
pd.set_option('display.width',200)
print(T.to_string(index=False))

# concordancia: rank-corr entre importancia do modelo e cada medida estatistica
def rc(a,b): return round(spearmanr(a,b)[0],3)
conc={
 'model_vs_MI_NHANES': rc(T.model_imp,T.MI_NH),
 'model_vs_MI_KNHANES': rc(T.model_imp,T.MI_KN),
 'model_vs_|spearman|_NHANES': rc(T.model_imp,T.spearman_NH.abs()),
 'model_vs_|spearman|_KNHANES': rc(T.model_imp,T.spearman_KN.abs()),
 'MI_estabilidade_NH_vs_KN': rc(T.MI_NH,T.MI_KN),
 'spearman_estabilidade_NH_vs_KN': rc(T.spearman_NH.abs(),T.spearman_KN.abs()),
}
# total correlation (gaussiana) do conjunto de features, por populacao
def tc(X):
    C=np.corrcoef(np.asarray(X).T); sign,logdet=np.linalg.slogdet(C)
    return round(float(-0.5*logdet),3)  # TC = -0.5*log(det(R))
conc['total_correlation_NHANES']=tc(Xnh); conc['total_correlation_KNHANES']=tc(Xkn)
json.dump(conc,open(f"{B}/outputs/tables/robustness_concordance.json","w"),indent=2,ensure_ascii=False)
print("\n=== CONCORDANCIA (Spearman rank-corr) ===")
for k,v in conc.items(): print(f"  {k}: {v}")
