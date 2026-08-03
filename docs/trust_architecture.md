# Trusted Clinical AI Platform (TCAP) Architecture

This document presents the architectures for identity management, Zero Trust bounds, clinical safety validation, auditing, and patient privacy compliance in NeuCareFlow.

---

## 1. Zero Trust Architecture

TCAP operates on a strict **Zero Trust** principle. No microservice, user, or device is trusted by default, regardless of network location.

```mermaid
graph TD
    GW[API Gateway] -->|Verify Bearer JWT / MFA| PE[Trust Policy Engine]
    PE -->|Check RBAC / ABAC| PL[Policy Enforcement Point]
    
    subgraph "Microservice Network Boundaries"
        PL -->|Authorize Service-to-Service| CI[Clinical Intelligence Service]
        CI -->|Authorize CKG Query| KG[Knowledge Graph Service]
        CI -->|Authorize Ingest| DT[Digital Twin Service]
    end

    subgraph "Auditing Layer"
        CI -->|Record Audit Event| AU[Audit Engine]
        DT -->|Record Audit Event| AU
    end
```

### Access Control Rules (RBAC + ABAC)

- **RBAC**: Controls system roles such as `Clinician`, `Nurse`, `Researcher`, and `Admin`.
- **ABAC**: Implements attribute checks:
  - *Geo-fencing IP Whitelist*: Network addresses outside allowed corporate subnets are rejected.
  - *Care Relationship Ownership*: A clinician can only edit/view patient data if they are assigned as their primary physician.
  - *Break-the-Glass Override*: Under clinical emergencies, clinicians can bypass standard limits. TCAP immediately marks these overrides as high-priority audits.

---

## 2. Privacy Architecture (Privacy by Design)

The **Trust Privacy Engine** implements critical data protections:

1. **Consent Management**: Validates active patient consent keys (`RESEARCH`, `SHARING`, `TREATMENT`, `TELEMEDICINE`) from `ConsentRecord`.
2. **Data Minimization**: Automatically filters patient attributes, returning only features explicitly requested for the execution context.
3. **Anonymization & k-Anonymity**: Redacts full names and Social Security Numbers, and aggregates age into decade boundaries (e.g., 40-49) when exporting research datasets.
4. **Retention Policies**: Enforces data pruning. Records exceeding the retention limits (e.g., 7 years for clinical logs) are flagged for deletion.

---

## 3. Model Governance & AI Safety Architecture

```
[Training Pipeline] ──> Log Dataset Lineage ──> Record Features
                                                     │
[Validation Panel] <── Submit Model for Review <─────┘
        │
        ├── Out-of-Distribution checking (physiological limits check)
        ├── Adversarial Float Noise checking (FGSM/PGD attacks detector)
        ├── Clinical Safety Rules (Contraindication filters)
        └── Approved by Clinical Panel?
                 ├── YES ──> Deploy active model
                 └── NO  ──> Trigger rollback to safe version
```
