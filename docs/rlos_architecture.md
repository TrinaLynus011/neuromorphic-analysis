# Research Laboratory Operating System (RLOS) Handbook

RLOS is the documentation and institutional memory layer for the NeuCareFlow project. It ensures that every hypothesis, dataset, model parameter, and architectural trade-off is recorded, searchable, and traceable.

---

## 1. Laboratory Organization Structure

RLOS registers resources into 8 decoupled categories:

```mermaid
graph TD
    A[Research Laboratory OS] --> B[Knowledge entries]
    A --> C[Daily Notebook logs]
    A --> D[Dataset catalog]
    A --> E[Model registry]
    A --> F[Publications archive]
    A --> G[Patent registry]
    A --> H[ADR Decision registry]
```

### Roles and Contributors

- **Principal Investigator (PI)**: Trina Lynus (Wipro & Biomedical AI Research Lab)
- **Lead Neuromorphic Architect**: Jane Doe (Biomedical AI Research Lab)
- **Senior Verification Engineer**: John Smith (Clinical Systems Division)

---

## 2. Repository & Versioning Standards

### Model Registry Standards
All model records must document:
- **Framework**: (e.g. Norse SNN, PyTorch, XGBoost)
- **Evaluation Reports**: Calibrated metrics including AUROC (target 0.882), absolute ATE (target 28.4%), and early lead warning hours (target 36.2 hours).
- **Deployment Status**: (e.g. OFFLINE, STAGING, PRODUCTION)

### Dataset Catalog Standards
All datasets must specify:
- **Dataset Type**: (e.g. SYNTHETIC, REAL)
- **Metadata**: Column schema mappings and patient cohort size.
- **Quality Reports**: Completeness logs and BLE telemetry simulation noise profile settings.

---

## 3. Contribution and Governance Guidelines

1. **Architecture Decision Records (ADRs)**: Any architectural change must be recorded as an ADR documenting context, decisions, consequences, and rejected alternatives.
2. **Daily Lab Logs**: Every validation run or code evolution optimization (e.g. delta modulator threshold tuning) must be committed to the Daily Notebook.
3. **Reproducibility Code**: Supplementary materials must include Docker verification scripts.
