# Table — Performance of the lab-free model (11 features), by target and cohort

AUC is threshold-independent. Operating-point metrics shown for KNHANES at the default
(0.5) and at a Korea-recalibrated threshold (Youden on KNHANES).

| Target | Cohort | AUC | Threshold | Acc | Sens | Spec | Prec | F1 |
|---|---|---|---|---|---|---|---|---|
| WHO-only | NHANES (internal) | 0.789 | — | — | — | — | — | — |
| WHO-only | KNHANES (frozen) | 0.793 | 0.5 | 0.798 | 0.247 | 0.957 | 0.623 | 0.353 |
| WHO-only | KNHANES (frozen) | 0.793 | recal 0.227 | 0.695 | 0.776 | 0.671 | 0.405 | 0.532 |
| WHO + anthropometric | NHANES (internal) | 0.945 | — | — | — | — | — | — |
| WHO + anthropometric | KNHANES (frozen) | 0.796 | 0.5 | 0.652 | 0.898 | 0.541 | 0.469 | 0.617 |
| WHO + anthropometric | KNHANES (frozen) | 0.796 | recal 0.977 | 0.701 | 0.792 | 0.66 | 0.513 | 0.623 |
