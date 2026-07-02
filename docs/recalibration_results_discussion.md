# Recalibration (adaptation scenario) — Table, Results & Discussion (manuscript draft)

Recalibration of the frozen NHANES model on the KNHANES cohort (WHO-only target), estimated by
5-fold cross-validation within KNHANES to avoid optimism. Platt scaling = logistic recalibration
of the model's log-odds; isotonic = non-parametric monotonic recalibration.

## Table Y. Frozen vs recalibrated performance (KNHANES, WHO-only; true prevalence 22.4%)

| Model | ROC-AUC | Brier | Calib. slope | Calib. intercept | Acc@0.5 | Sens@0.5 | Spec@0.5 | F1@0.5 |
|-------|---------|-------|--------------|------------------|---------|----------|----------|--------|
| Frozen (no recalibration) | 0.793 | 0.1414 | 1.26 | 0.17 | 0.798 | 0.247 | 0.957 | 0.353 |
| Platt (CV-recalibrated) | 0.793 | 0.1411 | 1.00 | 0.00 | 0.797 | 0.295 | 0.941 | 0.393 |
| Isotonic (CV-recalibrated) | 0.788 | 0.1411 | 0.93 | −0.07 | 0.798 | 0.258 | 0.953 | 0.363 |

Ideal calibration: slope = 1, intercept = 0.

---

## Results (draft text)

As an adaptation step, we recalibrated the frozen model on the Korean cohort using Platt scaling
and isotonic regression, estimated by 5-fold cross-validation within KNHANES (Table Y). As expected
for monotonic recalibration, discrimination was essentially unchanged (ROC-AUC 0.793 frozen vs
0.793 Platt, 0.788 isotonic). The frozen model was already close to well-calibrated in the Korean
cohort (calibration slope 1.26, intercept 0.17, Brier score 0.141); recalibration moved the
calibration slope to the ideal value of 1.00 and the intercept to 0.00 (Platt), with only a marginal
change in Brier score (0.1414 → 0.1411). At the default 0.5 probability threshold, sensitivity
increased modestly after recalibration (0.247 → 0.295) at a small cost in specificity
(0.957 → 0.941), reflecting the correction of a mild under-prediction in the high-risk range
(Fig. 6).

---

## Discussion (draft text)

The recalibration analysis clarifies the nature of the cross-population transfer. Because Platt and
isotonic recalibration are monotonic transformations of the predicted probability, they cannot and
did not alter the model's discrimination; ROC-AUC remained ≈0.79, confirming that the ability of
the lab-free model to rank Korean individuals by osteoporosis risk is intrinsic to the frozen model
and not an artefact of calibration. What recalibration addressed was the modest miscalibration that
remained after transfer: the frozen model exhibited a calibration slope slightly above unity (1.26)
and a small positive intercept (0.17), i.e. it under-dispersed and slightly under-estimated risk in
the higher-prevalence Korean population — the expected direction given that it was trained where
osteoporosis prevalence was lower (12% vs 22%). A single-parameter logistic (Platt) recalibration,
fit on Korean data, restored ideal calibration (slope 1.00, intercept 0.00). The improvement in the
Brier score was marginal, confirming that the frozen model was already near-calibrated and that the
recalibration is a light adaptation rather than a rescue.

These findings have a clear deployment implication. For use in a new population, the model can be
shipped frozen and adapted with a minimal, low-data recalibration step (a single logistic fit on a
local sample with DXA-confirmed labels), without re-training the ensemble or re-collecting the
predictor set. This separation — transferable discrimination plus inexpensive local recalibration —
is precisely the property desired of a practical, externally validated screening tool, and it is
consistent with current recommendations for the transportability of clinical prediction models.
