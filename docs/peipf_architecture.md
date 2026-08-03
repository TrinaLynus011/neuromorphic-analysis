# Patent Engineering & Intellectual Property Portfolio Framework (PEIPF)

PEIPF is a structured technical framework that transforms NeuCareFlow from a research prototype into a complete, commercialization-ready patent portfolio.

---

## 1. Architectural Structure

The system is organized into decoupled services and managers:

```mermaid
graph TD
    A[Patent API Router] --> B[Patent Service]
    B --> C[Patent Invention Discovery Engine]
    B --> D[Patent Claim Manager]
    B --> E[Patent Prior Art Manager]
    B --> F[Patent Commercialization Manager]
    B --> G[Patent Repository]
    G --> H[(Database)]
```

### Components

1. **`PatentService`**: Core orchestrator compiling patent drawing specifications, formatting 10-section technical specifications, and registering everything in the database.
2. **`PatentInventionDiscoveryEngine`**: Scans the CPCI codebase and automatically identifies 9 novel inventions (delta-encoded spike modulation, ODE trajectory digital twins, TCAP zero-trust blocks, SHAP ontological explainers).
3. **`PatentClaimManager`**: Drafts potential independent/dependent technical claims, builds claims dependency trees, and defines innovation coverage matrices.
4. **`PatentPriorArtManager`**: Computes technology comparison matrices, maps claims to differentiations, and indexes supporting scientific validation evidence (e.g. Norse SNN AUROC, edge battery draw).
5. **`PatentCommercializationManager`**: Analyzes Licensing Opportunities, sectors, technology readiness levels (currently TRL-4: Validation in simulated environment), value propositions, and commercial advantages.

---

## 2. API Reference

- **`POST /api/v1/patent/analyze`**: Runs discovery engine and compiles/saves all patent assets in the database.
- **`POST /api/v1/patent/portfolio`**: Creates a new empty patent portfolio manually.
- **`GET /api/v1/patent/families`**: Retrieves the 9 modular patent families and continuation paths.
- **`GET /api/v1/patent/evidence`**: Retrieves validation logs and scientific trial data validating claim items.
- **`GET /api/v1/patent/claims`**: Retrieves claims lists, dependency trees, and coverage matrices.
- **`GET /api/v1/patent/innovation`**: Retrieves discovered novel algorithms, metrics, data structures, and workflows.
- **`GET /api/v1/patent/report`**: Retrieves the final Technology Specification Package and Innovation/Novelty reports.

---

## 3. Database Schema Integrations

Integrates with the following tables:
- `patent_portfolios`: Top-level patent settings.
- `patent_innovation_registry`: Discovered inventions and novelty justifications.
- `patent_claims`: Independent/dependent technical claims and mappings.
- `patent_prior_art`: Prior art comparisons and similarity levels.
- `patent_evidence`: Scientific experiments linked as evidence.
- `patent_commercialization_assets`: Licensing opportunities and technology readiness.
