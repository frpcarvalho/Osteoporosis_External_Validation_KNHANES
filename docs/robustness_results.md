# Robustez da importância das features — resposta à Letter to the Editor

Métodos estatísticos complementares (Spearman ρ, Kendall τ, Mutual Information, Total
Correlation) aplicados às 11 features vs. alvo OP (WHO puro), em **NHANES** e **KNHANES**,
comparados com a importância derivada do modelo (média das `feature_importances_` dos 4
classificadores base). Imputação KNN intra-população. Responde a Oka, Yamazaki & Takefuji
(Comput. Biol. Med. 196, 2025, 110710).

## Associação direta feature–alvo e importância do modelo
Ordenado por importância do modelo.

| Feature | Spearman NH | MI NH | Spearman KN | MI KN | Imp. modelo |
|---------|------------|-------|-------------|-------|-------------|
| peso | −0.315 | 0.058 | −0.412 | 0.110 | **0.196** |
| atividade física | −0.117 | 0.006 | −0.101 | 0.012 | **0.167** |
| sexo | 0.143 | 0.010 | 0.227 | 0.030 | 0.129 |
| álcool | −0.106 | 0.007 | 0.186 | 0.014 | 0.118 |
| idade | 0.189 | 0.017 | 0.387 | 0.085 | 0.084 |
| tabaco | −0.019 | 0.009 | −0.114 | 0.012 | 0.083 |
| cálcio | −0.046 | 0.005 | −0.229 | 0.022 | 0.049 |
| IMC | −0.239 | 0.035 | −0.229 | 0.039 | 0.046 |
| altura | −0.215 | 0.027 | −0.361 | 0.073 | 0.046 |
| cintura | −0.228 | 0.027 | −0.211 | 0.031 | 0.043 |
| proteína | −0.092 | 0.002 | −0.251 | 0.034 | 0.040 |

## Concordância (Spearman rank-correlation)
| Comparação | Valor |
|---|---|
| Importância do modelo vs MI (NHANES) | **0.12** |
| Importância do modelo vs MI (KNHANES) | **−0.11** |
| Importância do modelo vs \|Spearman\| (NHANES) | 0.10 |
| Importância do modelo vs \|Spearman\| (KNHANES) | −0.11 |
| Estabilidade do MI entre populações (NH vs KN) | **0.63** |
| Estabilidade do Spearman entre populações | 0.49 |
| Total Correlation (redundância) — NHANES | 4.00 |
| Total Correlation (redundância) — KNHANES | 4.38 |

## Conclusões-chave
1. **A importância do modelo NÃO reflete a associação estatística real.** A concordância entre
   a importância derivada do modelo e a Mutual Information é quase nula (0.12 no NHANES) e até
   ligeiramente negativa na Coreia (−0.11). Ou seja, ordenar features pela importância do modelo
   dá uma imagem diferente da força real da relação variável–alvo — exatamente a preocupação da
   Letter to the Editor.
2. **Exemplos concretos do descasamento:**
   - *Atividade física*: 2ª mais importante para o modelo (0.167), mas das **mais fracas** na
     associação direta (MI ≈ 0.006–0.012) — sobrevalorizada pelo modelo.
   - *Idade*: associação direta **forte** (MI 0.085 na Coreia, ρ 0.39), mas importância de
     modelo apenas média (0.084) — subvalorizada.
   - *Peso*: o único caso de concordância clara — topo nas duas medidas.
3. **As medidas estatísticas diretas são mais reprodutíveis** entre populações (estabilidade do
   MI = 0.63) do que a concordância modelo–estatística — reforçando que medidas independentes do
   modelo dão uma interpretação mais fiável e transferível.
4. **Total Correlation** semelhante nas duas populações (4.00 vs 4.38) — estrutura de redundância
   das features comparável entre EUA e Coreia.

## Teste decisivo — Permutation Importance (KNHANES externo)
Queda de ROC-AUC ao baralhar cada feature no conjunto de validação externa (mede a
contribuição **out-of-sample**, o árbitro real entre "interação genuína" e "artefacto").

| Feature | Queda AUC (externa) | MI (KN) | Imp. modelo (impureza) |
|---------|---------------------|---------|------------------------|
| idade | **+0.097** | 0.085 | 0.084 |
| peso | **+0.094** | 0.110 | 0.196 |
| sexo | +0.033 | 0.030 | 0.129 |
| atividade física | +0.013 | 0.012 | 0.167 |
| IMC | +0.010 | 0.039 | 0.046 |
| altura | +0.008 | 0.073 | 0.046 |
| proteína | ≈0 | 0.034 | 0.040 |
| cintura | ≈0 | 0.031 | 0.043 |
| cálcio | ≈0 | 0.022 | 0.049 |
| tabaco | ≈0 | 0.012 | 0.083 |
| álcool | −0.004 | 0.014 | 0.118 |

**Leitura:** a *permutation importance* externa concorda com a **MI** (idade e peso são os
preditores que genuinamente importam), e **discorda** da importância por impureza (que
sobrevaloriza atividade física e álcool). Variáveis com importância de modelo alta mas MI baixa
(ex.: atividade física, álcool) **não confirmam** contribuição out-of-sample → eram artefacto da
métrica de impureza, não efeito real. A MI foi o guia mais fiável.

## Implicação para o paper
A interpretação baseada apenas na importância do modelo é frágil e não-transferível; deve ser
acompanhada por medidas estatísticas diretas (Spearman/Kendall/MI), como recomendado na Letter
to the Editor. Esta análise integra-se nos Materiais e Métodos como validação da interpretação.

Ficheiros: `outputs/tables/robustness_features.csv`, `outputs/tables/robustness_concordance.json`,
`scripts/` (robustez).
