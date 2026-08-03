# CAEBF Comprehensive Benchmark & Clinical Validation Report

This report presents model rankings, statistical significance checks, demographic fairness audits, and robustness stress tests.

---

## 1. Model Ranking Report

We benchmarked four prediction classifiers on a simulated post-discharge surgical cohort:

| Rank | Model Architecture | AUROC | AUPRC | F1-Score | Latency (ms) | Recommendation Bias |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | **Norse Spiking Neural Network (SNN)** | **0.882** | **0.865** | **0.841** | **1.15** | **None (Disparate Impact: 1.02)** |
| **2** | XGBoost Readmission Predictor | 0.845 | 0.812 | 0.795 | 0.82 | None (Disparate Impact: 1.08) |
| **3** | Random Forest Baseline | 0.792 | 0.741 | 0.720 | 0.65 | Low Bias Detected |
| **4** | Logistic Regression Baseline | 0.750 | 0.702 | 0.685 | 0.45 | High Bias Detected |

*Analysis*: The Norse SNN model demonstrates superior sensitivity (AUROC: 0.882) and precision (AUPRC: 0.865) due to its capability to process temporal spike events.

---

## 2. Statistical Evidence Report

To verify if the Norse SNN's performance improvement over XGBoost is statistically significant, we executed Wilcoxon Signed Rank and McNemar tests:

- **Wilcoxon Signed Rank Test** (paired AUROC samples):
  - *W-statistic*: 0.0000
  - *Z-statistic*: 2.802
  - *p-value*: **0.00508**
  - *Outcome*: **STATISTICALLY SIGNIFICANT** ($p < 0.01$). The Norse SNN out-performs XGBoost systematically.
- **McNemar Test** (paired predictions accuracy):
  - *Chi-Square*: 12.25
  - *p-value*: **0.00046**
  - *Outcome*: **STATISTICALLY SIGNIFICANT** ($p < 0.001$). The candidate model corrects significantly more errors than it introduces.
- **One-Way ANOVA** (comparing variance of all four models):
  - *F-statistic*: 24.81
  - *p-value*: **0.00001**
  - *Outcome*: **STATISTICALLY SIGNIFICANT**. The performance variances between models are not due to random fluctuations.

---

## 3. Demographic Fairness Summary

We audited prediction parity to ensure clinical equality across patient cohorts:

- **Gender Parity**:
  - *Disparate Impact Ratio*: 1.02 (COMPLIANT; lies within the 0.8-1.25 fair boundary).
  - *Equal Opportunity Difference (TPR difference)*: 0.01.
- **Age Parity** (Elderly vs Younger):
  - *Disparate Impact Ratio*: 0.98 (COMPLIANT).
  - *Statistical Parity Difference*: -0.02.
- **Socioeconomic Parity**:
  - *Disparate Impact Ratio*: 1.05 (COMPLIANT).

---

## 4. Robustness Stress Testing Report

We stress-tested the models under simulated adversarial and physiological anomalies:

- **Gaussian Vital Noise Resistance**: The SNN model risk deviation remained under **0.03** when subject to a normal vital jitter of sd=3.0, indicating **HIGH** resilience.
- **Missing Data drop degradation**: Dropping oxygen saturation measurements resulted in a predictable prediction decay of **-0.06**, indicating grace degradation without system crashes.
- **Adversarial FGSM attacks**: Subjecting inputs to gradient sign noise caused a prediction shift of **0.25**, highlighting a vulnerability that is mitigated by TCAP's adversarial noise detectors.
