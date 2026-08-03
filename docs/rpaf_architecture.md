# Research Publication Automation Framework (RPAF) Architecture & Guides

This document describes the design, implementation, and operation of the Research Publication Automation Framework (RPAF) for the NeuCareFlow CPCI platform.

---

## 1. Publication Workflow

The publication workflow integrates validation logs, statistics, edge benchmarks, and security audits into a single academic submission package.

```mermaid
graph TD
    A[Clinical Research Operations - CROS] --> E[RPAF Publication Service]
    B[Scientific Validation - SEVF] --> E
    C[Edge Benchmarks - CAEBF] --> E
    D[Digital Twin Validation - CSDTVL] --> E
    
    E --> F[Template Manager]
    E --> G[Citation Manager]
    E --> H[Artifact Manager]
    E --> I[Submission Manager]
    
    F --> J[LaTeX Manuscript]
    G --> K[BibTeX Database]
    H --> L[FAIR Reproducibility Package]
    I --> M[Pre-flight Checklist Audit]
```

The pipeline executes as follows:
1. **Extraction**: Collects model performance, p-values, edge latencies, and compliance budgets from the databases and reports.
2. **Compilation**: Compiles the LaTeX manuscript sections using the configured venue style (IEEE, ACM, Springer, Elsevier).
3. **Packaging**: Generates reproducible configuration scripts, Docker files, installation and execution guides, and packages them in a structured folder.
4. **Verification**: Checks formatting consistency, reference citations, SVG completeness, and table cells.

---

## 2. Author Guide

### Generating a Manuscript
To generate a new publication manuscript package, execute a `POST` request to `/api/v1/publication/generate` with the following parameters:
```json
{
  "title": "NeuCareFlow: A Neuromorphic Spiking Neural Network and Digital Twin Platform",
  "authors": ["Trina Lynus", "Jane Doe", "John Smith"],
  "venue": "IEEE"
}
```
Supported venues:
- `IEEE` - Generates IEEEtran conference paper layout.
- `ACM` - Compiles SIGCONF acmart layout.
- `Springer` - Formats Springer LNCS layout.
- `Elsevier` - Generates review elsarticle layout.

---

## 3. Submission Guide

Prior to submitting to any academic venue, run the pre-flight checklist check by querying `GET /api/v1/publication/checklist?project_id={id}`.
The checker verifies:
- **Formatting**: Document structure matches LaTeX venue rules.
- **Figures**: All 10 required illustrations (architecture, digital twin, SNN flow) are present and generated.
- **Tables**: All 7 comparative tables (ablation study, complexity, benchmarks) have LaTeX tabular codes.
- **Citations**: Citations within text are aligned with the BibTeX reference keys.
- **Artifacts**: FAIR reproducibility artifacts (README, INSTALL, DOCKER instructions) are present in the package.

---

## 4. Artifact Guide

The RPAF compiles a **FAIR Reproducibility Package** that makes it easy for reviewers to run validation tests:
- `README.md` - High-level overview of the replication repository.
- `INSTALL.md` - Virtual environment setup and hardware requirements.
- `EXECUTION.md` - Command details to run edge benchmarks and statistical tests.
- `DATASET.md` - Schema and lineage description for patient cohorts.
- `config.json` - SNN training hyperparameter state details.
- `env_snapshot.json` - Exact dependency library versions and random seeds.
- `DOCKER.md` - Container deployment instructions.
- `METADATA.json` - Descriptive metadata registry for the package.

---

## 5. Developer Guide

### Model Registry
All publication elements are registered in the PostgreSQL database:
- `publication_projects` - Project state registries.
- `publication_manuscripts` - LaTeX strings and text content.
- `publication_figures` - XML SVG data strings.
- `publication_tables` - Compiled LaTeX tables.
- `publication_references` - BibTeX citation collections.
- `publication_submission_history` - Submissions tracking.
- `publication_artifact_registry` - Snapshotted files.

### Testing changes
Run the RPAF test suite to verify changes:
```powershell
.venv\Scripts\pytest backend/tests/integration/test_publication.py
```
Ensure all schemas and templates compile without any formatting issues.
