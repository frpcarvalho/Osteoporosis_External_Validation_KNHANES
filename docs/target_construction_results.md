# Construção do alvo OP (KNHANES 2008–2011) — resultados

Script: `scripts/build_target.py`. Output: `data/processed/knhanes_target_dxa.csv`.
Critério: **WHO puro** (T ≤ −2.5 em qualquer sítio: FN, TF, SP). Referências da **fase 2**
(jovens adultos coreanos 20–30, por sexo, SD amostral ddof=1), espelhando
`reference_values_t_score.ipynb`.

## Amostra
- DXA empilhado 2008–2011: **21 303** (2008: 3583; 2009: 7920; 2010: 7043; 2011: 2757).
- Jovens adultos 20–30 (referências): **2509** (M=1097, F=1412).

## Valores de referência coreanos (mean BMD, SD), g/cm²
| Sítio | Masculino | Feminino |
|-------|-----------|----------|
| Colo do fémur (FN, `DX_NK_BMD`) | 0.908 (0.132) | 0.772 (0.103) |
| Fémur total (TF, `DX_TFM_BMD`) | 1.019 (0.123) | 0.887 (0.104) |
| Coluna (SP, `DX_LSP_BMD`) | 1.000 (0.119) | 0.963 (0.109) |

Nota: BMD coreana mais baixa que as referências NHANES (White/Black/Hispanic), o que
justifica usar referências coreanas (caso contrário a prevalência de OP seria sobrestimada).

## Prevalência OP (WHO puro)
| Grupo | n | OP | % |
|-------|---|----|---|
| Todos com DXA | 21 292 | 2711 | 12.7% |
| ≥50 anos | 9468 | 2072 | **21.9%** |
| ≥50 mulheres | 5419 | 1600 | **29.5%** |
| ≥50 homens | 4049 | 472 | **11.7%** |

## Validação cruzada contra a KDCA
- T-scores nossos vs T-scores KDCA (`DX_FN_Ts_A`): **r = 0.955**, diferença média −0.04.
- Prevalência OP ≥50: nossa **22.6%** vs KDCA (`DX_OST_*`==3) **24.9%**; concordância bruta
  **93.3%** (n=8831). Diferença coerente com o uso de referências próprias.

## Colunas-chave do output
`ID, cycle, year, sex, age, DX_NK_BMD, DX_TFM_BMD, DX_LSP_BMD, Tscore_fn/tf/sp, n_sites, OP`
(+ T-scores e classificação OST da KDCA para sensibilidade).

## Próximo
Merge com Basic DB (`id`↔`ID`) para montar as features, restringir a ≥50, aplicar o
modelo frozen e reportar métricas.
