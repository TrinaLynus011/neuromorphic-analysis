# NeuCareFlow: Event-Driven Explainable Healthcare Platform

An Event-Driven Explainable Healthcare Intelligence Platform for Continuous Hospital Readmission Prediction. This repository implements the complete project skeleton following Clean Architecture for the backend and a production-grade React/Next.js setup for the frontend client.

---

## 1. Repository Structure & Folder Hierarchy

Below is the directory tree of the initialized repository. Every python package includes a corresponding `__init__.py` file.

```text
neucareflow/
├── .github/
│   └── workflows/
│       └── ci-pipeline.yml           # CI Pipeline: linters, unit tests, and build dry-run
├── .vscode/
│   ├── settings.json                 # VS Code workspace settings (formatting & path bindings)
│   ├── launch.json                   # Startup configurations for local debugging
│   └── tasks.json                    # Helper commands for local environment builds
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── v1/                   # API routes and controllers (FastAPI)
│   │   ├── core/
│   │   │   ├── config/               # Settings management and environment validation
│   │   │   ├── logging/              # Structured logging configurations (structlog)
│   │   │   └── security/             # JWT utility structures and encryption helpers
│   │   ├── database/
│   │   │   └── models/               # SQLAlchemy ORM declarations (models)
│   │   ├── repositories/             # Data Access Abstraction Layer
│   │   ├── services/                 # Application Business Logic Orchestrations
│   │   ├── schemas/                  # Pydantic v2 DTO definitions
│   │   ├── middleware/               # HTTP Exception and CORSMiddleware definitions
│   │   ├── dependencies/             # DI Injectors (e.g. get_db_session, get_user)
│   │   ├── exceptions/               # Custom Clinical domain exception schemas
│   │   ├── utils/                    # Common helper modules
│   │   ├── ai/                       # Classical & Deep Learning model runtime hooks
│   │   ├── event_engine/             # Event Loop and Kafka Consumer/Producer wrappers
│   │   ├── explainability/           # Explainability calculation adapters (SHAP/LIME)
│   │   └── recommendation/           # Guideline mapping & RL policy evaluators
│   ├── tests/
│   │   ├── unit/                     # Backend isolated unit tests
│   │   ├── integration/              # Backend DB and event-broker integration tests
│   │   └── api/                      # Backend HTTP client testing
│   ├── migrations/
│   │   └── versions/                 # Alembic database migration scripts
│   ├── requirements.txt              # Backend package list
│   └── pyproject.toml                # Configuration for linters (black, ruff) and pytest
├── frontend/
│   ├── app/                          # Next.js App Router (Pages, layout, global css)
│   ├── components/                   # Reusable shadcn/ui React components
│   ├── hooks/                        # Custom React Hooks (WebSockets and API fetchers)
│   ├── services/                     # API client handlers
│   ├── types/                        # TypeScript type declarations
│   ├── lib/                          # Formatting & style utility functions
│   ├── styles/                       # Global Tailwind CSS configurations
│   ├── context/                      # React context providers (e.g. WebSocket context)
│   ├── providers/                    # Next.js layout providers (Theme, queries)
│   ├── public/                       # Static UI assets
│   ├── tests/
│   │   ├── component/                # Jest + React Testing Library component tests
│   │   ├── integration/              # Frontend API synchronization tests
│   │   └── e2e/                      # Playwright E2E system flows
│   └── package.json                  # Frontend package configurations and scripts
├── research/
│   ├── datasets/                     # Synthetic patient cohorts and EHR data profiles
│   ├── experiments/                  # Hyperparameter tuning notebooks and code scripts
│   ├── evaluation/
│   │   └── metrics/                  # Performance evaluation metrics (F1, AUROC, AUPRC)
│   ├── results/                      # Prediction logs and model outputs
│   ├── paper/                        # Academic research publication drafts
│   └── figures/                      # Explanatory charts and diagrams
├── docs/
│   ├── adr/                          # Architectural Decision Records (ADRs)
│   ├── api/                          # OpenAPI, AsyncAPI design documents
│   └── research/                     # Neuromorphic and SNN mapping blueprints
├── .env.example                      # Reference environmental configurations
├── .gitignore                        # Git exclusion rules
├── .pre-commit-config.yaml           # Git Pre-commit hook definitions
├── LICENSE                           # Project License definition
├── Makefile                          # Unified build and automation commands
└── docker-compose.yml                # Multi-container orchestration (local stack)
```

---

## 2. Directory Rationale Matrix

### 2.1. Backend Directory Layout (`backend/app/`)

| Folder | Why It Exists | Target Files | Dependent Modules | Future Neuromorphic Module Hook |
| :--- | :--- | :--- | :--- | :--- |
| `api/v1/` | Defines HTTP REST & WebSocket controllers. Exposes entry points to the web clients. | `router.py`, `patients.py`, `predictions.py` | Depends on `dependencies/`, `schemas/`, and `services/`. | Future neuromorphic control endpoints (e.g. spike frequency calibrations) will mount here. |
| `core/config/` | Centralizes system settings. Loads and validates environment variables. | `settings.py` | Imported by every system module requiring config (e.g. `database/`, `event_engine/`). | Configuration params for neuromorphic simulation time-steps ($dt$) or hardware grid maps. |
| `core/logging/` | Configures structured JSON logs (`structlog`) for audit trails. | `logger.py` | Used globally across all application files. | Tracks spike drop-rates, neuron state overflows, or neuromorphic coprocessor hardware faults. |
| `core/security/` | Manages data encryption and access checks. | `crypto.py` | Imported by HTTP endpoints inside `api/v1/` and authentication pipelines. | Secures local model weights in Federated Learning training rounds. |
| `database/models/` | Declares relational structures for SQLAlchemy ORM mapping. | `base.py`, `patient.py`, `prediction.py` | Used by `repositories/` to execute queries. | Stores synapse connectivity matrices or neuron activation thresholds for SNNs. |
| `repositories/` | Decouples data query operations from application services. | `base.py`, `patient_repo.py` | Depends on database models. Imported by `services/`. | Fetches historical patient data profiles to generate SNN simulation inputs. |
| `services/` | Contains clinical business logic orchestrations. | `patient_service.py`, `prediction_service.py` | Depends on `repositories/` and `schemas/`. Imported by `api/v1/`. | Integrates SNN predictions with patient state updates, orchestrating execution pipelines. |
| `schemas/` | Validates HTTP payloads and data shapes using Pydantic. | `patient_schema.py`, `prediction_schema.py` | Used by `api/v1/`, `services/`, and `repositories/`. | Validates input spike train matrices and output neural firing statistics. |
| `middleware/` | Manages HTTP request wrappers (cors, exceptions). | `exception_middleware.py` | Loaded dynamically at FastAPI application initialization. | Logs performance profiling for neuromorphic hardware operations. |
| `dependencies/` | Implements dependency injection (DI) for database sessions and repos. | `db_session.py` | Injected into API endpoints. | Injects mock SNN environments during testing or live coprocessor instances in production. |
| `exceptions/` | Defines clinical validation exceptions. | `clinical_exceptions.py` | Used by `services/` and `repositories/`. Translated by `middleware/`. | Catches simulation convergence failures or hardware interface timeouts. |
| `ai/` | Hosts classical and deep learning inference modules. | `predictor.py` | Called by `services/` to generate readmission predictions. | Serves as the primary mounting point for Spiking Neural Network (SNN) wrappers. |
| `event_engine/` | Manages Kafka event loops and message brokers. | `kafka_producer.py`, `kafka_consumer.py` | Runs in background processes. Interacts with `services/`. | Transforms incoming telemetry events into discrete spike streams (Delta/Rate Coding). |
| `explainability/` | Generates feature attributions (SHAP/LIME). | `interpreter.py` | Called by `services/` when prediction events trigger. | Maps SNN firing paths back to input neurons to generate spike-timing attributions. |
| `recommendation/` | Coordinates clinical rule matches and RL policies. | `policy.py` | Dependent on `services/` and `repositories/`. | Uses SNN state representations in RL models to simulate clinical scenarios. |

### 2.2. Frontend Directory Layout (`frontend/`)

| Folder | Why It Exists | Target Files | Dependent Modules | Future Neuromorphic Hook |
| :--- | :--- | :--- | :--- | :--- |
| `app/` | Root of Next.js App Router. Defines pages and layouts. | `layout.tsx`, `page.tsx` | Imports elements from `components/` and `providers/`. | Displays real-time spike train graphs and neuromorphic grid layouts. |
| `components/` | Reusable React UI components (shadcn/ui based). | `Card.tsx`, `RiskGauge.tsx` | Used across `app/` page paths. | Houses customized d3-canvas components to visualize neural network structures. |
| `hooks/` | Custom hooks for state management (WebSockets). | `useWebSocket.ts` | Imported by page layouts to receive real-time streams. | Hooks into real-time SNN output streams for immediate visualization. |
| `services/` | Manages external HTTP requests to the backend API. | `apiClient.ts` | Imported by custom hooks. | Retrieves SNN weight matrices or simulation data for visualization. |
| `types/` | Defines TypeScript type contracts. | `patient.ts`, `prediction.ts` | Used throughout the frontend application. | Defines data contracts for SNN membrane potentials and spike times. |
| `lib/` | Reusable client-side helper functions. | `utils.ts` | Imported by components. | Formats raw spike times into clean temporal charts. |
| `styles/` | Global stylesheet settings. | `globals.css` | Loaded by the main page layout. | Styles SNN activation animations (e.g. neuron firing colors). |
| `context/` | Manages global React states. | `WebsocketContext.tsx` | Wrapped around page hierarchies. | Shares continuous vital statistics streams across UI widgets. |
| `providers/` | Wraps application layout with config wrappers (Theme). | `ThemeProvider.tsx` | Mounted in root layout. | Standardizes layout settings for rendering libraries. |

### 2.3. Research Directory Layout (`research/`)

| Folder | Why It Exists | Target Files | Dependent Modules | Future Neuromorphic Hook |
| :--- | :--- | :--- | :--- | :--- |
| `datasets/` | Holds synthetic data profiles for testing models. | `mimic_synthetic.csv` | Loaded by experiments and clinical tests. | Contains raw EEG/ECG datasets used to train spike encoders. |
| `experiments/` | Houses exploratory research notebooks. | `snn_hyperparams.ipynb` | Refers to `datasets/` and `evaluation/`. | Prototyping rate coding vs. delta coding encoders. |
| `evaluation/` | Code implementing clinical accuracy scoring. | `metrics/accuracy.py` | Run by CI/CD workflows and notebooks. | Evaluates SNN predictive accuracy against classical baselines. |
| `results/` | Output logs, predictions, and model weights. | `snn_weights.bin` | Referenced by research papers. | Stores synaptic weight profiles after SNN training runs. |
| `paper/` | Houses academic research manuscripts. | `paper.tex` | Refers to `figures/` and `results/`. | Documenting SNN readmission prediction performance. |
| `figures/` | Stores charts generated by experiments. | `snn_firing_rates.png` | Linked in the final paper drafts. | Houses spike raster plots and model comparison charts. |

---

## 3. System Architecture & Dependency Graphs

### 3.1. Package Dependencies (Runtime Directives)
```mermaid
graph TD
    Dashboard[frontend Client] -->|HTTP / WebSockets| FastAPI[backend/app/api]
    FastAPI -->|Extracts DI Context| Deps[backend/app/dependencies]
    FastAPI -->|Invokes orchestrations| Services[backend/app/services]
    Services -->|Validates Contracts| Schemas[backend/app/schemas]
    Services -->|Fetches Data| Repos[backend/app/repositories]
    Repos -->|Uses Models| Models[backend/app/database/models]
    Models -->|Queries DB| DB[(PostgreSQL)]
    
    Services -->|Evaluates ML| AI[backend/app/ai]
    Services -->|Submits Event| KafkaBroker{Kafka Engine}
    
    KafkaBroker -->|Triggers Background| Consumer[backend/app/event_engine]
    Consumer -->|Triggers Attributions| XAI[backend/app/explainability]
    Consumer -->|Checks Policy| Recommender[backend/app/recommendation]
```

### 3.2. Module Dependency Diagram
```mermaid
classDiagram
    class PatientService {
        +get_readmission_risk()
    }
    class PatientRepository {
        +get_by_id()
    }
    class DBConnection {
        +get_db_session()
    }
    class PatientModel {
        +id
        +ehr_data
    }
    class PatientSchema {
        +patient_id
        +risk_score
    }
    class ModelPredictor {
        +predict()
    }

    PatientService --> PatientRepository : uses
    PatientService --> ModelPredictor : uses
    PatientRepository --> PatientModel : queries
    PatientRepository --> DBConnection : gets session
    PatientService --> PatientSchema : returns DTO
```

---

## 4. Development Roadmap & Build Order

```text
Phase 1: Database & Core Models
   └── [Build Order: 1] Setup PostgreSQL database schemas and migrations (backend/app/database/models)
   └── [Build Order: 2] Establish Repository Abstractions (backend/app/repositories)

Phase 2: Ingestion & Event Broker
   └── [Build Order: 3] Configure Kafka event consumer and producer templates (backend/app/event_engine)

Phase 3: Core Service Layer
   └── [Build Order: 4] Implement business logic handlers (backend/app/services)
   └── [Build Order: 5] Mount ML/SNN wrappers and explainability hooks (backend/app/ai, backend/app/explainability)

Phase 4: API Presentation
   └── [Build Order: 6] Mount FastAPI routes, middlewares, and DI dependencies (backend/app/api)

Phase 5: Frontend & Dashboard
   └── [Build Order: 7] Setup Next.js UI component rendering and WebSocket hooks (frontend/)
```

---

## 5. Suggested Git Commits

To ensure clean project history and trace dependencies, use these standardized commits during development:
1. `feat(infra): initialize clean repository skeleton, pre-commit scripts, and VS Code configurations`
2. `feat(db): declare database models and initialize migrations using Alembic`
3. `feat(core): setup settings loader, structlog, and custom exception middleware`
4. `feat(repos): implement repository abstractions for patient state extraction`
5. `feat(events): configure Kafka consumer-producer client classes and protobuf contracts`
6. `feat(ai): design abstract ModelPredictor interfaces and mock XGBoost runner`
7. `feat(xai): initialize SHAP explainability calculations and mapping pipelines`
8. `feat(services): implement core patient risk orchestration services`
9. `feat(api): mount FastAPI routers, dependency injectors, and error adapters`
10. `feat(frontend): initialize Next.js App Router, global styles, and client adapters`
