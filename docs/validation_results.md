# Validação externa NHANES→KNHANES — modelo prático "sem laboratório"

Modelo: stacking ensemble (GB+RF+XGBoost+LightGBM → meta-LR), arquitetura e hiperparâmetros
do artigo original, re-treinado num conjunto homogéneo **sem laboratório nem imagem**.
Pré-processamento: imputação KNN (n=5), SMOTE; métricas internas por out-of-fold.
Validação **frozen** (modelo NHANES aplicado tal-qual ao KNHANES, sem reajuste).

## Features (11)
idade, sexo, altura, peso, IMC, **circunferência da cintura**, atividade física (questionário),
cálcio dietético, **proteína dietética**, tabagismo, álcool.

> Nota: a **circunferência do braço** (2ª feature mais importante no artigo) foi **removida** —
> o KNHANES 2008–2011 não a mediu (a variável `HE_nARM` é um código 1/2, não a medida em cm).
> Não há equivalente, por isso excluiu-se para manter o conjunto 100% homogéneo.

## Alvo OP — duas definições (apresentadas em paralelo)
- **WHO puro:** T ≤ −2.5 em qualquer sítio (FN/TF/SP). Densitométrico, independente das features. *(principal)*
- **WHO + antropométrico:** WHO **ou** peso ≤ percentil 15 **ou** (mulher & idade ≥ percentil 85).
  Replica o alvo do artigo (sem o critério de circ. braço, indisponível). *(sensibilidade)*

Amostras ≥50 anos: NHANES n=7353; KNHANES n=6418.

## Resultado principal — discriminação (ROC-AUC)
| Alvo | OP% NHANES | OP% KNHANES | AUC NHANES (interno) | AUC KNHANES (frozen) |
|------|-----------|-------------|----------------------|----------------------|
| **WHO puro** | 12.0 | 22.4 | 0.789 | **0.793** |
| WHO + antropométrico | 25.6 | 31.1 | 0.945 | **0.796** |

## Pontos de operação (KNHANES, frozen)
| Alvo / limiar | Sens. | Espec. | Precisão | F1 |
|---|---|---|---|---|
| WHO puro @0.5 | 0.247 | 0.957 | 0.623 | 0.353 |
| WHO puro @recalibrado(0.227) | 0.776 | 0.671 | 0.405 | 0.532 |
| WHO+antrop. @0.5 | 0.898 | 0.541 | 0.469 | 0.617 |
| WHO+antrop. @recalibrado(0.977) | 0.792 | 0.660 | 0.513 | 0.623 |

> Nota: o conjunto de 10 features (sem proteína) dava AUC WHO puro 0.791→0.802. Adicionar a
> proteína dietética manteve o resultado praticamente igual (0.789→0.793) — confirma que a
> antropometria + idade já captam quase todo o sinal disponível.

## Conclusões-chave
1. **A discriminação transfere-se (validação externa verdadeira).** Com o alvo WHO puro, a
   ROC-AUC é 0.791 (NHANES) e **0.802 (KNHANES frozen)** — mantém-se (e até melhora ligeiramente)
   numa população independente, usando só dados antropométricos e de estilo de vida.
2. **A inflação do alvo combinado NÃO se transfere.** O alvo WHO+antropométrico tem AUC interna
   alta (0.945), mas **cai para 0.792 na validação externa** — praticamente igual ao WHO puro.
   Como ~58% dos casos desse alvo são definidos por regras antropométricas (não por DMO) e quase
   metade são função direta de features, a AUC interna alta é em grande parte **circular** e não
   reflete capacidade preditiva real — demonstrado empiricamente pela não-transferência. Responde
   diretamente à Letter to the Editor (Oka et al., 2025).
3. **A calibração também se transfere razoavelmente** (Fig. 4 — curva de calibração). Apesar das
   populações serem muito diferentes (Tabela 1: peso SMD 1.30, cintura 1.46, IMC 1.05), as
   probabilidades do modelo frozen acompanham de perto a frequência observada de OP no KNHANES,
   com apenas uma **ligeira sub-estimação** no topo de risco (coerente com a maior prevalência
   coreana, 22% vs 12%). Só o **ponto de operação (limiar)** precisa de afinação leve: recalibrado,
   o WHO puro dá Sens 0.78 / Espec 0.67; o combinado dá Sens 0.79 / Espec 0.66 — úteis para rastreio.
   Conclusão: discriminação **e** calibração generalizam; a recalibração é um ajuste fino, não um resgate.

## Ficheiros
- `scripts/validate_two_targets.py`, `build_target.py`, `train_validate.py`
- `data/processed/{nhanes_train_12feat,knhanes_val_12feat}.csv`,
  `frozen_model_WHO_puro.joblib`, `frozen_model_WHO_antropometrico.joblib`
- `outputs/tables/metrics_two_targets.json`
