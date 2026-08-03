# Clinical Simulation & Digital Twin Validation Laboratory (CSDTVL) Architecture

This document describes the design, implementation, and workflows of the CSDTVL framework in NeuCareFlow.

---

## 1. System Architecture Overview

CSDTVL transforms the Digital Twin from a passive forecasting node into an active simulation laboratory. It allows researchers to run control-treatment virtual trial arms and validate intervention timings (e.g. drug changes, early follow-ups) safely in a synthetic environment.

```mermaid
graph TD
    subgraph "Twin Simulation Engine"
        SE[Twin Simulator] -->|Recovery Trajectories| DB[(PostgreSQL Database)]
        SE -->|Cohort Sizing| DB
    end

    subgraph "Causal Inference"
        CF[Counterfactual Engine] -->|What-If Projections| DB
        CI[Causal Engine] -->|ATE / Confounder CI| DB
    end

    subgraph "Virtual Trial Manager"
        TM[Trial Manager] -->|Arm Allocations| DB
        TM -->|Evidence Summary Reports| ER[(Evidence Reports)]
    end
```

---

## 2. Patient Trajectory & Homeostasis Simulation

The **Twin Simulator** maps physiological recovery over consecutive daily intervals.
- Vital variables drift back toward healthy homeostasis levels (target HR: 70, SpO2: 98.5%, Temp: 36.6°C).
- Intervention overrides (e.g. poor adherence, delayed check-ins, sensor drops) introduce vital perturbations that shift the risk trajectory upward.
- Risk probabilities are computed using a physiological logistic regression formula.

---

## 3. Causal & Counterfactual Engines

1. **Average Treatment Effect (ATE)**: Calculates the absolute change in readmission risk between control and treatment groups, along with 95% normal confidence bounds.
2. **Confounder Sensitivity Analysis**: Audits how robust the estimated treatment effect is to unobserved physiological confounding factors.
3. **What-If Engine**: Evaluates clinical outcome questions:
   - *What if adherence improved to 100%?*
   - *What if follow-up delayed by N days?*
   - *What if vital measurements are missing?*
