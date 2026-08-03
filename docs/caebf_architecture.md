# Clinical AI Evaluation & Benchmarking Framework (CAEBF) Architecture

This document describes the design, implementation, and workflows of the CAEBF framework in NeuCareFlow.

---

## 1. System Architecture Overview

CAEBF isolates the benchmarking operations of medical machine learning models and platform features. This establishes standard pipelines for auditing prediction accuracy, statistical parity, and robustness under stress.

```mermaid
graph TD
    subgraph "Significance Pipelines"
        ST[Stats Pipeline] -->|Paired Wilcoxon| DB[(PostgreSQL Database)]
        ST -->|Contingency McNemar| DB
        ST -->|One-Way ANOVA| DB
    end

    subgraph "Resilience Auditing"
        FE[Fairness Evaluator] -->|Disparate Impact / Equal Opportunity| DB
        RE[Robustness Evaluator] -->|Gaussian Jitter / OOD / FGSM| DB
    end

    subgraph "Publication Export"
        PA[Asset Builder] -->|LaTeX Tables| CO[Scientific Manuscripts]
        PA -->|Vector SVGs ROC/PR| CO
    end
```

---

## 2. Statistical Pipeline Engine

CAEBF performs advanced, non-parametric checks to confirm that newer model performance is statistically significant:

1. **Wilcoxon Signed Rank Test**: Evaluates pairs of prediction outcomes without assuming normal data distributions, returning a z-statistic and exact p-value.
2. **McNemar Test**: Evaluates nominal contingency tables comparing correct vs incorrect predictions between two classifiers to flag if a candidate model has a significantly lower error rate.
3. **One-Way ANOVA**: Analyzes variance across three or more group models (e.g. Norse SNN, XGBoost, Random Forest, Logistic Regression).

---

## 3. Fairness & Demographic Parity Checks

The **Fairness Evaluator** audits predictions across four critical demographic splits:
- **Age**: Elderly ($\ge$ 65) vs Younger ($<$ 65).
- **Gender**: Female vs Male.
- **Clinical Severity**: High comorbidity index vs Low comorbidity index.
- **Socioeconomic Status**: Low income vs High income.

For each demographic, it computes:
- **Disparate Impact Ratio**: Selection rate of unprivileged group divided by selection rate of privileged group. (Balanced range: 0.8 to 1.25).
- **Statistical Parity Difference**: Difference in selection rates.
- **Equal Opportunity Difference**: Difference in True Positive Rates (TPR) between groups.
