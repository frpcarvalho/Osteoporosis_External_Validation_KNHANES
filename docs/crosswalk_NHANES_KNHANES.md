# Crosswalk NHANES ↔ KNHANES 2008–2011 + auditoria de cobertura de features

Primeira passagem, a partir da inspeção directa dos ficheiros SAS (Basic DB `HNYR_ALL`,
824 colunas; DXA `HNYR_DXA`). A confirmar nomenclatura/unidades com os codebooks
(이용지침서) dos ciclos IV e V.

## 1. Ground truth — DXA (KNHANES) → sítios do artigo
Construção do alvo OP (critério WHO T-score ≤ −2.5 em qualquer sítio).

| Sítio (artigo) | NHANES | KNHANES (BMD) | KNHANES (T-score) | KNHANES (classif. WHO KDCA) |
|----------------|--------|---------------|-------------------|------------------------------|
| Colo do fémur (femoral neck) | DXXFEM_DXXNKBMD | `DX_NK_BMD` | `DX_FN_Ts_A` | `DX_OST_FN` |
| Fémur total (total femur ↔ total hip) | DXXFEM_DXXOFBMD | `DX_TFM_BMD` | `DX_F_Ts_A` | `DX_OST_TF` |
| Coluna lombar (spine) | DXXSPN_DXXOSBMD | `DX_LSP_BMD` (L1–L4: `DX_L1_BMD`…`DX_L4_BMD`) | `DX_S_Ts_A` | `DX_OST_LS` |

Notas:
- Equivalência **total hip ↔ total femur** documentada: o KNHANES fornece fémur total
  (`DX_TFM_BMD`), que mapeia sobre o "total femur" do NHANES/artigo.
- A KDCA já fornece T-scores (`DX_*_Ts_A`) e classificação de OP (`DX_OST_*`). Mesmo assim,
  para replicar a metodologia do artigo, a abordagem preferida é recalcular T-scores a partir
  de jovens adultos coreanos (20–30 anos) por sexo, usando os valores de BMD. Os `DX_OST_*`
  servem para análise de sensibilidade/validação cruzada da prevalência.

## 2. Crosswalk de features (top do modelo, Fig.5 + robustez)

| Feature (artigo) | NHANES | KNHANES 2008–2011 | Estado |
|------------------|--------|-------------------|--------|
| Idade | DEMO_RIDAGEYR | `age` | ✅ presente (4 anos) |
| Género | DEMO_RIAGENDR | `sex` | ✅ presente |
| Altura | BMX_BMXHT | `HE_ht` | ✅ presente |
| Peso | BMX_BMXWT | `HE_wt` | ✅ presente |
| IMC | BMX_BMI | `HE_BMI` | ✅ presente |
| Circunferência do braço | BMX_BMXARMC | `HE_nARM` (candidato) | ⚠️ presente, confirmar c/ codebook |
| Cálcio (dieta) | DR1TOT_DR1TCALC | `N_CA` (recordatório nutricional) | ✅ presente |
| Fosfatase alcalina | BIOPRO_LBXSAPSI | `HE_ALP` | ✅ presente |
| Gordura saturada | DR1TOT_DR1TSFAT | `N_` (nutriente; confirmar var) | ⚠️ a localizar |
| Peso há 1 ano | WHQ_WHD050 | (questionário peso prévio; a localizar) | ⚠️ a localizar |
| Atividade física | PAQ_* | `pa_high`, `pa_mid`, `pa_walk`, `BE3_*`, `BE5_*` | ✅ presente (codificação IPAQ diferente) |
| **Força de preensão (grip)** | (NHANES posterior) | **ausente** | ❌ não existe em 2008–2011 |
| **Folato** | FOLATE_LBDFOLSI | **ausente** | ❌ não existe |
| **Estradiol (sérico)** | TST_LBXEST | **ausente** (só questionário estrogénio/TH: `HW_*`) | ❌ biomarcador ausente |
| Circunferência da cintura (extra) | — | `HE_wc` | ✅ disponível (proxy/extra) |

## 3. Features em falta — estratégia (para Materiais e Métodos)
Confirmadas ausentes em toda a janela 2008–2011 (coerente com o antecipado no projeto):
- **Força de preensão**: introduzida em ciclos KNHANES posteriores. Estratégia: exclusão
  com reporte do impacto; eventual remodelação sem a feature como análise de sensibilidade.
- **Folato sérico**: ausente. Estratégia: imputação (KNN, como no pipeline original) ou
  exclusão; reportar impacto na performance.
- **Estradiol sérico**: ausente (existe só questionário de uso de estrogénio/terapia
  hormonal em mulheres, `HW_*` — proxy categórico fraco, não equivalente). Estratégia:
  imputação ou exclusão; documentar.

Como o modelo frozen espera todas as features, decidir entre: (a) imputar as ausentes
(preservando o modelo tal como está) vs. (b) reportar também um cenário re-treinado sem as
features indisponíveis. Recomendação: reportar a validação frozen com imputação das ausentes,
e uma análise de sensibilidade sem elas.

## 4. Variáveis de desenho amostral (a usar nas métricas ponderadas)
Pesos e estratos presentes nos ficheiros: `wt_*` (vários pesos), `kstrata`, `psu`.
Restringir a ≥50 anos (`age >= 50`), coerente com o artigo.

## 5. Próximos passos
1. Confirmar com codebook: `HE_nARM` (circ. braço), gordura saturada, peso há 1 ano.
2. Localizar restantes features do conjunto completo (extrair `feature_names_in_` do
   `.joblib` para fixar a lista exacta — ainda pendente).
3. Fundir Basic DB + DXA por `ID`, por ano, e empilhar 2008–2011.
4. Construir alvo OP (T-scores recalculados a partir de jovens 20–30, por sexo).
5. Aplicar modelo frozen e reportar métricas (accuracy, precision, recall, F1, ROC-AUC,
   matriz de confusão), espelhando o artigo.
