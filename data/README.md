# Data access

The raw microdata used in this study are **not redistributed** in this repository
because both surveys require registration and acceptance of data-use terms. The
analysis scripts regenerate all harmonized, de-identified analytic datasets and
derived variables directly from the official sources.

## NHANES (training population)

- Source: U.S. National Center for Health Statistics, CDC — https://www.cdc.gov/nchs/nhanes/
- Cycles: 2007–2008, 2009–2010, 2011–2012, 2013–2014
- Files used: `DEMO_*`, `BMX_*`, `DR1TOT_*`, `PAQ_*`, `SMQ_*`, `ALQ_*`,
  and the DXA files `DXXFEM_*` / `DXXSPN_*` (femur and spine BMD, used only to
  build the ground-truth osteoporosis label).

## KNHANES (external-validation population)

- Source: Korea Disease Control and Prevention Agency (KDCA) — https://knhanes.kdca.go.kr/
- Cycles: 2008, 2009, 2010, 2011 (the only cycles with DXA, Hologic Discovery).
- The DXA sub-study exists only in the July/2008–May/2011 window.
- DXA variables: `DX_NK_BMD` (femoral neck), `DX_TFM_BMD` (total femur ↔ total
  femur in the index study), `DX_LSP_BMD` (lumbar spine); merge key `id`/`ID`.

## Expected local layout (ignored by git)

```
data/
  raw/        # place the downloaded NHANES/KNHANES files here
  processed/  # produced by the scripts (analytic CSVs, frozen model .joblib)
```

## Important methodological note

DXA-derived measurements (BMD, T-scores) are used **only** to construct the
osteoporosis ground-truth label. They are never used as model inputs — the
predictor set is deliberately laboratory- and imaging-free.
