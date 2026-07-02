# Laboratory-free osteoporosis screening: NHANES → KNHANES external validation

This repository contains the code, documentation and results for the **frozen
external validation** of a laboratory- and imaging-free machine-learning model
for osteoporosis (OP) screening. A stacking ensemble developed on the U.S.
population (NHANES) is applied **unchanged (frozen)** to the Korean population
(KNHANES), with a model-independent interpretation of feature importance.

It is the third step of a connected line of research:

1. **Original model** — Carvalho & Gavaia (2025a), *Computers in Biology and Medicine* 192, 110289.
2. **Interpretation** — reply to Oka et al.'s Letter to the Editor: Carvalho & Gavaia (2025b), *Comput. Biol. Med.* 196, 110711.
3. **External validation (this repository)** — transportability across a different ancestry, body habitus and survey instrument.

Related original-model repository: https://github.com/frpcarvalho/Osteoporosis_Risk_Prediction

## Study at a glance

- **Model:** stacking ensemble — Gradient Boosting + Random Forest + XGBoost +
  LightGBM base learners, logistic-regression meta-classifier; KNN imputation
  (k=5) and SMOTE applied within cross-validation folds.
- **Predictors (11, harmonized and laboratory-free):** age, sex, height, weight,
  BMI, waist circumference, physical activity, dietary calcium, dietary protein,
  smoking, alcohol. No blood tests and no imaging are required to run the model.
- **Ground truth:** WHO criterion (T-score ≤ −2.5 at femoral neck, total femur
  or lumbar spine) from DXA, with sex-specific reference values from Korean young
  adults (20–30 years). DXA is used **only** for labelling, never as an input.
- **Design:** *frozen* external validation (true external validation) plus an
  optional light *recalibration* (Platt / isotonic) as a deployment step.

## Key results (WHO-only target, adults ≥50 years)

| Metric | NHANES (internal, n=7,353) | KNHANES (frozen, n=6,418) |
|---|---|---|
| OP prevalence | 12.0% | 22.4% |
| ROC-AUC | 0.789 | 0.793 |
| Recall (recalibrated threshold) | — | 0.78 |
| F1-score (recalibrated threshold) | — | 0.53 |
| Calibration slope (frozen) | — | 1.26 → 1.00 after Platt |

Discrimination transferred almost unchanged and was consistent by sex
(women 0.757, men 0.772). The composite **WHO+anthropometric** target inflated
internal performance (AUC 0.945) that collapsed externally (0.796), exposing the
circularity of anthropometry-defined labels. A Western reference nearly doubled
the estimated prevalence (39.6% vs 21.9%). Model-derived importance correlated
poorly with mutual information; permutation importance confirmed age and weight
as the only consistently informative predictors — supporting the use of
model-independent benchmarks.

## Repository layout

```
scripts/    Python pipeline (see order below)
docs/       Methods documentation: crosswalk, target construction, results tables
results/
  tables/   Metrics, recalibration, reference-sensitivity, robustness (JSON/CSV)
  figures/  Publication figures at 300 dpi
data/       Access instructions only (raw microdata are not redistributed)
```

## Reproducing the analysis

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

Place the NHANES and KNHANES source files under `data/raw/` (see `data/README.md`),
then run the pipeline in order:

```bash
python scripts/build_target.py          # DXA-based WHO osteoporosis label (KNHANES)
python scripts/train_validate.py        # train on NHANES, freeze, validate on KNHANES
python scripts/validate_two_targets.py  # WHO-only vs WHO+anthropometric targets
python scripts/metrics_and_sex.py       # formal metrics + sex-stratified analysis
python scripts/table1_and_calibration.py# cohort table + calibration
python scripts/recalibration.py         # Platt / isotonic recalibration
python scripts/robustness.py            # Spearman, Kendall, MI, total correlation, permutation
python scripts/make_figures.py          # figures
```

## Reporting

The study follows the **TRIPOD+AI** reporting framework for prediction models.

## Citation

If you use this code, please cite:

> Carvalho, F. R., & Gavaia, P. J. (2026). Transportability of a laboratory-free
> machine-learning model for osteoporosis screening: a frozen NHANES-to-KNHANES
> external validation with model-independent interpretation.

and the original model:

> Carvalho, F. R., & Gavaia, P. J. (2025). Enhancing osteoporosis risk prediction
> using machine learning: A holistic approach integrating biomarkers and clinical
> data. *Computers in Biology and Medicine*, 192, 110289.
> https://doi.org/10.1016/j.compbiomed.2025.110289

## License

MIT — see [LICENSE](LICENSE).

## Authors

- Filipe R. Carvalho — ORCID [0000-0002-1468-0305](https://orcid.org/0000-0002-1468-0305)
- Paulo J. Gavaia — ORCID [0000-0002-9582-1957](https://orcid.org/0000-0002-9582-1957)

Centre of Marine Sciences (CCMAR/CIMAR LA) and Faculty of Medicine and Biomedical
Sciences, University of Algarve, Faro, Portugal.
