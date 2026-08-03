# Clinical Research Operating System (CROS) Architecture

This document describes the design, implementation, and workflows of the CROS scientific framework in NeuCareFlow.

---

## 1. System Architecture Overview

CROS decouples clinical operational streams from scientific studies, creating a standardized runtime layer for testing model configurations, verifying clinical utility, and enforcing absolute reproducibility.

```mermaid
graph TD
    subgraph "Core Registry Services"
        PR[Research Project Registry] -->|1-to-Many| HY[Hypotheses Registry]
        PR -->|1-to-Many| SC[Study Protocols Registry]
        PR -->|1-to-Many| DR[Dataset FAIR Registry]
        PR -->|1-to-Many| PA[Publication Asset Registry]
    end

    subgraph "Execution Pipeline"
        ER[Experiment Run] -->|Log Snapshot| RL[Reproducibility Log Engine]
        ER -->|Evaluate| SF[Statistical Framework]
    end

    RL -->|Saves Env context| EL[ExperimentLog DB Table]
    SF -->|T-Test, Effect Size| SV[StatisticalValidation DB Table]
```

---

## 2. Hypothesis & Study Protocol Management

Every scientific project is structured around a central **Research Question** and **Hypothesis Statement**.

- **Study Protocols**: Enforce strict population boundaries:
  - *Inclusion Criteria*: E.g., post-discharge surgical patients, age boundaries, baseline heart rates.
  - *Exclusion Criteria*: E.g., patients under hospice care, missing vital data, active terminal alerts.
- **Protocol Versioning**: Ensures that modifications to inclusion/exclusion filters trigger new protocol versions, preserving historical cohort lineage.

---

## 3. Statistical Framework

CROS integrates mathematical calculations to evaluate prediction efficacy without external heavy statistical software:

1. **Independent Two-Sample T-Test**: Compares AUROC values between new model iterations and standard baselines, computing exact degrees of freedom and p-value probabilities.
2. **Cohen's d Effect Size**: Measures the standardized magnitude of difference between two prediction risk profiles.
3. **Bootstrapping**: Evaluates metric distributions by drawing $N$ resamples with replacement to identify 95% confidence intervals.
4. **Power & Sample Size Estimation**: Computes achieved statistical power or estimated sample size needed to detect clinical differences.

---

## 4. Reproducibility Snapping Workflow

For every model run or simulation:
- **Immutable Git Commit**: Captured as a reference point of code state.
- **Docker Image tag**: Ensures container runtime environments are consistent.
- **System Platform Config**: Logs OS architecture, memory parameters, and compiler details.
- **Random Seed Lock**: Python and deep learning random generator seeds are logged to database tables.
