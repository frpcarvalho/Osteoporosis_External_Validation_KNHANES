import pandas as pd, numpy as np

SITES={'fn':'DX_NK_BMD','tf':'DX_TFM_BMD','sp':'DX_LSP_BMD'}
KDCA_OST={'fn':'DX_OST_FN','tf':'DX_OST_TF','sp':'DX_OST_LS'}
keep=['ID','year','sex','age']+list(SITES.values())+[c for c in ['DX_FN_Ts_A','DX_F_Ts_A','DX_S_Ts_A','DX_OST_FN','DX_OST_TF','DX_OST_LS'] ]

frames=[]
for yr in ['08','09','10','11']:
    d=pd.read_sas(f'hn{yr}_dxa.sas7bdat',format='sas7bdat',encoding='latin1')
    cols=[c for c in keep if c in d.columns]
    d=d[cols].copy(); d['cycle']=f'20{yr}'
    frames.append(d)
df=pd.concat(frames,ignore_index=True)
print("Total DXA empilhado:", len(df))
print("Por ciclo:", df['cycle'].value_counts().sort_index().to_dict())

# Referencias jovens adultos 20-30 por SEXO (sem etnia)
ref={}
ya=df[(df['age']>=20)&(df['age']<=30)]
print(f"\nJovens adultos 20-30: {len(ya)}  (M={int((ya.sex==1).sum())}, F={int((ya.sex==2).sum())})")
print("\n--- Valores de referência (mean, SD amostral) ---")
for s,col in SITES.items():
    ref[s]={}
    for sx,lbl in [(1,'male'),(2,'female')]:
        data=ya[ya.sex==sx][col].dropna()
        m,sd=data.mean(),data.std()  # ddof=1
        ref[s][sx]=(m,sd)
        print(f"  {s.upper()} {lbl:6s}: n={len(data):4d}  mean={m:.3f}  SD={sd:.3f}")

# T-scores
for s,col in SITES.items():
    t=np.full(len(df),np.nan)
    for sx in [1,2]:
        m,sd=ref[s][sx]; mask=(df.sex==sx)&df[col].notna()
        t[mask.values]=(df.loc[mask,col]-m)/sd
    df[f'Tscore_{s}']=t

# Alvo OP WHO puro: T<=-2.5 em qualquer sitio (usando sitios disponiveis)
tcols=['Tscore_fn','Tscore_tf','Tscore_sp']
df['n_sites']=df[tcols].notna().sum(axis=1)
df['OP']=(df[tcols]<=-2.5).any(axis=1).astype(int)
# exigir pelo menos 1 sitio medido
df.loc[df['n_sites']==0,'OP']=np.nan

print("\n=== PREVALÊNCIA OP (WHO puro) ===")
def prev(sub,nome):
    v=sub['OP'].dropna()
    print(f"  {nome:28s} n={len(v):5d}  OP={int(v.sum()):4d}  ({100*v.mean():.1f}%)")
prev(df,"Todos (com DXA)")
prev(df[df.age>=50],"≥50 anos")
prev(df[(df.age>=50)&(df.sex==2)],"≥50 mulheres")
prev(df[(df.age>=50)&(df.sex==1)],"≥50 homens")

# guardar
out='/sessions/pensive-trusting-cray/mnt/BMD/paper/Computers_in_Biology_and_Medicine/KNHANES/data/processed/knhanes_target_dxa.csv'
df.to_csv(out,index=False)
print("\nGuardado:", out, "shape", df.shape)
df.to_pickle('/tmp/knhanes/target.pkl')
