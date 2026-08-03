# Explainability Science & Trust Validation Framework (ESTVF) Architecture

This document describes the design, implementation, and workflows of the ESTVF framework in NeuCareFlow.

---

## 1. System Architecture Overview

ESTVF elevates explanation validation from graphical charts into a mathematically rigorous clinical validation workflow.

```mermaid
graph TD
    subgraph "Explanation Science Engine"
        SE[Science Engine] -->|Simplicity Entropy| VM[(Validation Metrics Table)]
        SE -->|Fidelity Correlation| VM
        SE -->|Completeness Sum| VM
        SE -->|Temporal Stability Cosine| VM
    end

    subgraph "Trust Analytics"
        TA[Analytics Engine] -->|Clinician Agreement Kappa| TS[(Trust Scores Table)]
        TA -->|Survey Human Factors| TS
        TA -->|Composite Trust Index| TS
    end

    subgraph "Subsystem Connectors"
        CKG[Clinical Knowledge Graph] <-->|Ontological Relations| SE
        DT[Digital Twin Trajectories] <-->|Simulation Alignment| SE
    end
```

---

## 2. Explanation Quality Metrics

ESTVF quantifies model explanation validity across several parameters:

1. **Completeness**: Evaluates if the sum of feature attributions equals the difference between model output and base expected values.
2. **Simplicity (Entropy)**: Measures the concentration of feature attributions. If a few variables explain the readmission risk, the explanation is simple and highly interpretable.
3. **Fidelity**: Checks explanation consistency under local inputs perturbation.
4. **Temporal Stability**: Cosine similarity of feature weights over adjacent steps, ensuring that small temporal adjustments in vitals do not result in volatile explanations.

---

## 3. Human Factors & Survey Analytics

ESTVF logs clinician interpretability questionnaires to monitor cognitive load and user fatigue:
- **Decision Confidence**: Rated from 0.0 to 1.0.
- **Cognitive Load Score**: Rated from 1.0 (minimal effort) to 5.0 (high mental strain).
- **Agreement Analysis**: Calculates Cohen's Kappa between double-blind clinician ratings.
