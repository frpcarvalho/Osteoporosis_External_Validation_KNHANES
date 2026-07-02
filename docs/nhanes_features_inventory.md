# Inventário de features NHANES — base para o crosswalk

Fonte: `../NHANES/nhanes_combined_processed.csv` (dataset processado, nomes harmonizados
`COMPONENTE_VARIÁVEL`) e `../NHANES/predict.ipynb` (pipeline de predição).
Modelo: `../NHANES/models/stacking_ensemble_model.joblib`.

## Alvo e colunas EXCLUÍDAS das features (independência face ao DXA)
`target`, percentis (`BMI_percentil`, `RIDAGEYR_percentil`, `BMXWT_percentil`,
`BMXHT_percentil`, `BMXARMC_percentil`), T-scores (`T_score_fn`, `T_score_tf`,
`T_score_sp`) e medidas DXA (`DXXFEM_DXXNKBMD`, `DXXFEM_DXXOFBMD`, `DXXFEM_DXAFMRD0`,
`DXXSPN_DXXOSBMD`, `DXXT4_DXXANTEH`, `DXXT7_DXXPT16Y`, `DXXT8_DXXPOSTH`).

## Features candidatas (modelo) — ~63 variáveis
Demográficas/sociais: `DEMO_RIDAGEYR` (idade), `DEMO_RIAGENDR` (género),
`DEMO_RIDRETH1` (etnia), `DEMO_DMDHREDU` (educação), `DEMO_DMDHRGND`, `DEMO_FIAINTRP`,
`DEMO_SDMVPSU`.
Antropometria: `BMX_BMXHT` (altura), `BMX_BMXWT` (peso), `BMX_BMXARMC` (circ. braço), `BMI`.
Bioquímica: `BIOPRO_LBXSAPSI` (fosfatase alcalina), `FOLATE_LBDFOLSI` (folato),
`TST_LBXEST` (estradiol).
Dieta (recordatórios 24h): `DR1TOT_DR1TCALC` (cálcio), `DR1TOT_DR1TSFAT` (gordura sat.),
`DR1TOT_DRD370U`, `DR1IFF_DR1_020`, `DR2TOT_DR2DRSTZ`, `DR2TOT_WTDRD1`, `DR2TOT_DR2TATOA`,
`DR2TOT_DR2BWATZ`, `DS1TOT_*` (suplementos).
Questionários: `WHQ_WHD050` (peso há 1 ano), `WHQ_WHD020`, `WHQ_WHD140`, `WHQ_WHQ030`,
`WHQ_WHQ040`, `OSQ_OSQ060`/`OSQ_OSQ080` (osteoporose/fraturas auto-reportadas),
`MCQ_MCQ080`, `PFQ_PFQ057`, `HUQ_HUQ010`, `SLQ_SLQ060`, `ALQ_ALQ101` (álcool),
`DUQ_DUQ240`, `INQ_INQ020`/`INQ_INQ030` (rendimento), `OCQ_OCD150`, `OHQ_OHQ875`,
`DIQ_DIQ180`.
Atividade física: `PAQ_PAQ605`, `PAQ_PAQ635`, `PAQ_PAQ650`, `PAXDAY_PAXSSNDP`.
Pressão arterial: `BPX_BPXDI2`, `BPX_BPACSZ`, `BPX_PEASCST1`.
Força muscular (grip): `MGX_MGXH2T1`.
Saúde oral (periodontal/dentária): vários `OHXPER_*`, `OHXDEN_OHX30TC`.

## Top features (análise de robustez — resposta à Letter to the Editor)
De `../NHANES/feature_comparison_results.csv` (Spearman ρ, Kendall τ, Mutual Information):

| Feature | Descrição | Spearman ρ |
|---------|-----------|-----------|
| `BMX_BMXWT` | Peso | −0.490 |
| `BMX_BMXARMC` | Circunferência do braço | −0.470 |
| `WHQ_WHD050` | Peso há 1 ano | −0.435 |
| `BMX_BMI` | IMC | −0.403 |
| `DEMO_RIDAGEYR` | Idade | +0.330 |
| `BMX_BMXHT` | Altura | −0.265 |
| `DEMO_RIAGENDR` | Género | +0.162 |
| `DR1TOT_DR1TSFAT` | Gordura saturada | −0.116 |
| `DR1TOT_DR1TCALC` | Cálcio dietético | −0.083 |
| `BIOPRO_LBXSAPSI` | Fosfatase alcalina | +0.047 |

## Aberto (a confirmar)
Falta extrair `feature_names_in_` do `.joblib` para fixar o conjunto EXACTO e ordenado e
resolver a ambiguidade colunas brutas vs. `*_imputed`. Bloqueado por erro de leitura de
binários no sandbox (Resource deadlock no mount); a retomar.
