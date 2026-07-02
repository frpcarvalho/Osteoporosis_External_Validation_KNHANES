# Reference-value sensitivity — Table, Results & Discussion (manuscript draft)

## Table X. Estimated osteoporosis prevalence in KNHANES adults ≥50 years under three young-adult reference standards (WHO criterion, T ≤ −2.5 at any of femoral neck, total femur or lumbar spine)

| Group (≥50) | Korean self-derived (phase-2)¹ | Western (NHANES III, White)² | Published, Hologic manufacturer³ |
|-------------|-------------------------------|------------------------------|----------------------------------|
| Overall | **21.9%** | 39.6% | ~22% (KDCA cross-check 24.9%) |
| Women | 29.5% | 49.4% | 38.0% |
| Men | 11.7% | 26.4% | 7.3% |

¹ Mean and SD of BMD from KNHANES young adults aged 20–30 years, computed separately by sex
(replicating the phase-2 methodology of the index study). n = 9,468 (women 5,419; men 4,049).
² NHANES III young-adult White reference (the phase-1 reference of the index study), applied to
the Korean BMD values. ³ Choi et al. (KNHANES 2008–2011), manufacturer (Hologic) reference.

---

## Results (draft text)

To construct the osteoporosis ground truth we applied the WHO densitometric criterion
(T-score ≤ −2.5 at the femoral neck, total femur, or lumbar spine). Because the T-score depends
on the young-adult reference used, and because the index model was developed with references
derived from a non-Asian population, we performed a reference-value sensitivity analysis
(Table X). Using sex-specific references derived from Korean young adults aged 20–30 years
(KNHANES 2008–2011), the estimated osteoporosis prevalence among adults ≥50 years was 21.9%
overall (29.5% in women, 11.7% in men). This estimate agreed closely with the prevalence obtained
from the KDCA's own densitometric classification embedded in the survey (24.9%; 93.3% case-level
agreement) and with the overall figure reported for the Korean population (~22%). In contrast,
applying a Western young-adult reference (NHANES III, White) to the same Korean BMD measurements
nearly doubled the estimated prevalence, to 39.6% overall (49.4% in women, 26.4% in men). The
previously published estimate based on the manufacturer (Hologic) reference (38.0% in women, 7.3%
in men) lay between the two. The choice of reference therefore had a first-order effect on the
estimated burden of disease, and consequently on the target used for model validation.

---

## Discussion (draft text)

The young-adult reference used to compute the T-score had a substantial and systematic effect on
the estimated prevalence of osteoporosis in this Asian cohort. Applying a Western (NHANES III,
White) reference to Korean bone-density measurements inflated the estimated prevalence by roughly
80% relative to a population-specific reference (39.6% vs 21.9% overall). This is the expected
consequence of the lower peak bone mass of Korean young adults compared with their White
counterparts: when the reference mean is set higher than the population's true peak BMD, a larger
fraction of individuals fall below the −2.5 threshold. This phenomenon is well documented for the
Korean population, where reference-value choice has repeatedly been shown to change both prevalence
estimates and fracture-risk classification. It reinforces a key methodological point for
cross-population validation: applying densitometric references derived from one ethnic group to
another biases the diagnostic label, and any model validated against such a biased label inherits
that bias in its apparent prevalence, calibration and operating characteristics.

By deriving sex-specific references from Korean young adults — replicating the methodology used in
the index study rather than importing its numeric reference values — we obtained a prevalence
(21.9%) concordant with the survey provider's own classification (93% agreement) and with the
Korean literature. We regard this as the most appropriate target for an external validation in the
Korean population, because it reflects the true national osteoporosis burden rather than an
artefact of a foreign reference. The residual differences from the manufacturer-based published
figures (women 29.5% vs 38.0%; men 11.7% vs 7.3%) stem from the specific young-adult sample and
from the sex-specific reference approach; the male estimate in particular is sensitive to whether
a male or a female young-adult reference is adopted, an unresolved issue in the field. We therefore
report all three references transparently (Table X) rather than asserting a single correct value.

For the present study, the practical implication is twofold. First, the discrimination of the
lab-free model transferred across populations independently of the reference choice (ranking is
invariant to a monotonic re-scaling of the threshold), whereas the apparent prevalence — and hence
the optimal decision threshold — did not, underscoring the need for population-specific
recalibration in deployment. Second, the analysis illustrates, with a concrete clinical endpoint,
the broader argument that model-derived quantities must be interpreted against population-
appropriate, model-independent benchmarks — the same principle that motivated our complementary
statistical assessment of feature importance.

---

### Suggested citations
- Choi YJ, et al. Prevalence of osteoporosis in Korean adults aged 50 years or older… *J Bone
  Miner Res.* 2012. (manufacturer/Hologic reference; women 38.0%, men 7.3%)
- Prevalence of Osteoporosis in the Korean Population (KNHANES 2008–2011). *Yonsei Med J.* 2014.
- Studies on the effect of the Korean reference value on osteoporosis prevalence and fracture-risk
  prediction.
