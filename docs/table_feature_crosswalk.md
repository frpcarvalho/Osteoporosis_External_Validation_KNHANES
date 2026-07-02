# Table — Feature crosswalk NHANES ↔ KNHANES (harmonized lab-free model, 11 features)

All features are anthropometric, dietary-recall or questionnaire-based (no blood/laboratory and
no imaging), and are available in every cycle of both surveys (NHANES 2007–2014; KNHANES 2008–2011).

| # | Feature | NHANES variable(s) | KNHANES variable(s) | Units | Type / harmonized encoding |
|---|---------|--------------------|---------------------|-------|----------------------------|
| 1 | Age | `DEMO_RIDAGEYR` | `age` | years | continuous — direct |
| 2 | Sex | `DEMO_RIAGENDR` | `sex` | — | binary (1 = male, 2 = female) — direct |
| 3 | Height | `BMX_BMXHT` | `HE_ht` | cm | continuous — direct (measured) |
| 4 | Weight | `BMX_BMXWT` | `HE_wt` | kg | continuous — direct (measured) |
| 5 | Body mass index | `BMX_BMXBMI` | `HE_BMI` | kg/m² | continuous — direct (measured) |
| 6 | Waist circumference | `BMX_BMXWAIST` | `HE_wc` | cm | continuous — direct (measured) |
| 7 | Physical activity | `PAQ605,PAQ620,PAQ635,PAQ650,PAQ665` | `pa_high, pa_mid, pa_walk` | — | ordinal 0/1/2 — derived (0 = none, 1 = moderate, 2 = vigorous) |
| 8 | Dietary calcium | `DR1TCALC` | `N_CA` | mg/day | continuous — direct (24-h recall) |
| 9 | Dietary protein | `DR1TPROT` | `N_PROT` | g/day | continuous — direct (24-h recall) |
| 10 | Smoking status | `SMQ020, SMQ040` | `BS3_1` | — | ordinal 0/1/2 — derived (0 = never, 1 = former, 2 = current) |
| 11 | Alcohol use | `ALQ101` | `BD1` | — | binary 0/1 — derived (0 = non-drinker, 1 = current drinker) |

## Ground truth (DXA) — used only to build the OP target, never as model input
| Site | NHANES | KNHANES |
|------|--------|---------|
| Femoral neck BMD | `DXXFEM_DXXNKBMD` | `DX_NK_BMD` |
| Total femur BMD | `DXXFEM_DXXOFBMD` | `DX_TFM_BMD` |
| Lumbar spine BMD | `DXXSPN_DXXOSBMD` | `DX_LSP_BMD` |

Total femur ↔ total hip equivalence documented: the KNHANES total-femur BMD (`DX_TFM_BMD`) maps
onto the NHANES "total femur" site.

## Features of the original (index) model that could NOT be harmonized
Excluded because not measured in KNHANES 2008–2011 (confirmed in the official KDCA variable
codebook): **mid-upper arm circumference** (`HE_nARM` is "arm used for blood-pressure measurement",
not a circumference), **hand grip strength** (introduced in later KNHANES cycles), **serum folate**,
**serum estradiol**, **25-hydroxyvitamin D** and **serum creatinine** (lab files unavailable across
all cycles). **Menopausal status** was available only in 2010–2011 and was therefore not used.
