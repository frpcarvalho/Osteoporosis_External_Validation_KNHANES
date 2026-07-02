# Crosswalk das 15 features finais do modelo (Fig. 5) → KNHANES 2008–2011

Lista definitiva do modelo publicado (Fig. 5, importância %). Mapeamento para variáveis
KNHANES (Basic DB `HNYR_ALL`). A confirmar nomes/unidades com codebook.

| # | Feature (artigo) | NHANES | Imp.% | KNHANES | Estado |
|---|------------------|--------|-------|---------|--------|
| 1 | Idade | DEMO_RIDAGEYR | 6.04 | `age` | ✅ direto |
| 2 | Circ. do braço | BMX_BMXARMC | 5.61 | `HE_nARM` | ✅ direto |
| 3 | Peso | BMX_BMXWT | 5.30 | `HE_wt` | ✅ direto |
| 4 | Género | DEMO_RIAGENDR | 3.28 | `sex` | ✅ direto |
| 5 | IMC | BMI | 2.71 | `HE_BMI` | ✅ direto |
| 6 | Cálcio (dieta) | DR1TOT_DR1TCALC | 2.42 | `N_CA` | ✅ direto |
| 7 | Folato | FOLFMS_LBDFOTSI | 2.28 | — | ❌ ausente |
| 8 | Altura | BMX_BMXHT | 2.23 | `HE_ht` | ✅ direto |
| 9 | Força de preensão | MGX_MGXH2T1 | 2.21 | — | ❌ ausente |
| 10 | Fosfatase alcalina | BIOPRO_LBXSAPSI | 2.16 | `HE_ALP` | ✅ direto |
| 11 | Atividade física | PAXDAY_PAXSSNDP (acelerómetro) | 2.14 | `pa_high/pa_mid/pa_walk` ou `BE3_*/BE5_*` (questionário) | ⚠️ proxy |
| 12 | Timing de refeição | DR1IFF_DR1_020 | 2.14 | `N_INTK` / freq. refeições | ⚠️ fraco/a confirmar |
| 13 | Gordura saturada | DR1TOT_DR1TSFAT | 2.09 | `N_FAT` (só gordura total?) | ⚠️ parcial |
| 14 | Estradiol | TST_LBXEST | 1.95 | — | ❌ ausente |
| 15 | Peso há 1 ano | WHQ_WHD050 | 1.90 | (questionário; a localizar no codebook) | ⚠️ a confirmar |

## Síntese
- **✅ Diretas (8):** idade, sexo, altura, peso, IMC, circ. braço, cálcio, fosfatase alcalina.
- **❌ Ausentes (3):** folato, força de preensão, estradiol (= exatamente as antecipadas).
- **⚠️ Proxy/parcial (4):** atividade física (questionário vs. acelerómetro), gordura
  saturada (talvez só gordura total), timing de refeição, peso há 1 ano.

## Estratégia (a reportar em Materiais e Métodos)
- **Frozen:** fornecer as 15 features; imputar as 3 ausentes (KNN, como no original) e os
  proxies onde aplicável; reportar com caveats.
- **Re-treino/recalibração:** re-treinar na Coreia com as features disponíveis (8 diretas +
  4 proxies) como cenário de adaptação e análise de sensibilidade.
- Restringir a ≥50 anos. Merge Basic DB↔alvo por `id`(Basic)↔`ID`(DXA).
