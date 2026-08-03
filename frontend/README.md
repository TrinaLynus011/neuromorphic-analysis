# NeuCareFlow Platform - Frontend Architecture & Developer Guide

Welcome to the frontend workspace for **NeuCareFlow**: Continuous Post-Discharge Clinical Intelligence Platform. This application is a high-performance, medical-grade healthcare cockpit built on **Next.js 14/15 (App Router)**, **React**, **TypeScript**, **Tailwind CSS**, and **TanStack Query**.

---

## 1. Frontend Architecture

The frontend is built as a pure consumer of the FastAPI backend platform. It does not access the database directly, instead utilizing an asynchronous HTTP client wrapper with automated JWT access token injection and sliding refresh token rotation.

```
frontend/
├── app/                  # Next.js App Router layouts & page components
│   ├── (auth)/           # Authentication page group (login, register)
│   └── (protected)/      # Monitored clinical workspace (dashboard, patients, research, admin)
├── components/           # Component library
│   └── ui/               # Reusable primitive UI widgets (cards, dialogs, buttons)
├── context/              # React state containers (Auth context session data)
├── lib/                  # Shared utilities (class merger cn helper)
├── providers/            # Higher-order React providers (theme, query client)
├── services/             # API client integration logic (fetch hooks, Axios-like wrappers)
└── types/                # Strict TypeScript typings matching backend DTO schemas
```

---

## 2. Component Hierarchy

```
RootLayout (app/layout.tsx)
 ├── QueryProvider
 ├── ThemeProvider
 └── AuthProvider
      ├── (auth) Group [No Sidebar, No Headers]
      │    ├── LoginPage (app/(auth)/login/page.tsx)
      │    └── RegisterPage (app/(auth)/register/page.tsx)
      │
      └── (protected) Group [Authenticated Sidebar, Live Alerts, Theme Toggles]
           ├── ProtectedLayout (app/(protected)/layout.tsx)
           │    ├── Sidebar Navigation
           │    ├── Top Nav Header (Search, Alerts Dropdown, Light/Dark Switch)
           │    └── Main Workspace View Router
           │         ├── ClinicalDashboard (app/(protected)/dashboard/page.tsx)
           │         │    ├── Summary Metrics (Active Patients, Critical Alarms, Low Risk)
           │         │    ├── Patient Clinical Roster (Table with filter/search options)
           │         │    └── Recharts Pie Chart (Risk Splitting Distribution)
           │         │
           │         ├── PatientProfileWorkspace (app/(protected)/patients/[id]/page.tsx)
           │         │    ├── Patient Demographics Info Card
           │         │    └── Workspace Tabs Dashboard:
           │         │         ├── Tab 1: Clinical Telemetry (Log Heart Rate form & Recharts Area Graph)
           │         │         ├── Tab 2: Explainability (Recharts Risk Evolution & SHAP attribution bar charts)
           │         │         ├── Tab 3: Decision Sandbox (Recommendations review lists & outcome sliders)
           │         │         └── Tab 4: Chronological Timeline (Scrollable event milestones with zoom scale)
           │         │
           │         ├── ResearchDashboard (app/(protected)/research/page.tsx)
           │         │    ├── Benchmark Plots (ROC Curves, PR Curves, Calibration Plot)
           │         │    ├── Run Experiment Pipeline (Synthetic database triggers & Model SNN training runs)
           │         │    └── LaTeX Assets & Stats (LaTeX table code, bootstrap auditing metrics)
           │         │
           │         └── AdminDashboard (app/(protected)/admin/page.tsx)
           │              ├── API Gateway latency monitors
           │              ├── Docker Container Status Grid (Postgres, Neo4j, Kafka, Backend status)
           │              └── Audit Logs (Archiving controls & unmodifiable database transaction tables)
```

---

## 3. Routing Diagram

```
                 / (Root traffic router: Redirects to /dashboard or /login)
                 │
       ┌─────────┴─────────┐
       ▼                   ▼
    /login             /dashboard (Clinical Dashboard)
    /register              │
                           ├── /patients/[id] (Patient profile workspace)
                           ├── /research      (Spiking neural network benchmarking)
                           └── /admin         (System health & diagnostic control)
```

---

## 4. State Management Model

```
                    ┌────────────────────────┐
                    │     QueryProvider      │
                    │  (TanStack Query Cache)│
                    └───────────┬────────────┘
                                │ (API Server Sync)
     ┌──────────────────────────┼──────────────────────────┐
     ▼                          ▼                          ▼
┌──────────────┐          ┌──────────────┐          ┌──────────────┐
│  AuthContext │          │ ThemeContext │          │  Fetch Cache │
│ (User state) │          │(Light / Dark)│          │(Telemetry DB)│
└──────────────┘          └──────────────┘          └──────────────┘
```

- **React Context**: Used for lightweight, reactive client state (active user profiles, layout themes, responsive sidebars).
- **TanStack Query (React Query)**: Used for all asynchronous server state (caching patient details, batch predictions, SNN training runs). Query invalidation triggers automated interface updates.

---

## 5. API Integration Guide

Endpoints are consumed under `frontend/services/` by our fetch-based client wrapper:

| Endpoint Path | Method | Service Mapped | Mapped Purpose |
| :--- | :--- | :--- | :--- |
| `/auth/login` | `POST` | `authService.login` | Exchanges OAuth2 password credentials for JWT access/refresh tokens. |
| `/auth/register` | `POST` | `authService.register` | Registers a new clinical staff account. |
| `/patients/` | `GET` | `patientsService.listPatients` | Lists active, non-soft-deleted patient records. |
| `/patients/` | `POST` | `patientsService.createPatient` | Creates a new patient file, auditing executor profile. |
| `/clinical-intelligence/predict` | `POST` | `intelligenceService.predictReadmission` | Computes continuous SNN readmission risk for a patient. |
| `/clinical-intelligence/predict/batch` | `POST` | `intelligenceService.predictBatch` | Batch scores risk probability across multiple patient UUIDs. |
| `/clinical-intelligence/risk/{patient_id}` | `GET` | `intelligenceService.getPatientRiskEvolution` | Returns patient risk evolution trajectory and SHAP attributions. |
| `/recommendations/generate` | `POST` | `recommendationsService.generateRecommendation` | Evaluates clinical rules and generates prioritized recommendations. |
| `/recommendations/review` | `POST` | `recommendationsService.reviewRecommendation` | Approves, rejects, or implements clinical decisions. |
| `/recommendations/simulate` | `POST` | `recommendationsService.simulateRecommendationOutcome` | Runs physiological simulation outcomes sandbox calculations. |
| `/research/run` | `POST` | `researchService.runExperimentPipeline` | Seeds synthetic cohort databases, runs model trainings, and exports assets. |
| `/admin/audit-logs` | `DELETE` | `apiClient.delete` | Admin archiving of transaction tables. |

---

## 6. Developer Guide

### Setup Instructions

1. **Install dependencies**:
   ```bash
   npm install --legacy-peer-deps
   ```

2. **Setup environment variables**:
   Create a `.env.local` inside the frontend directory:
   ```env
   NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
   ```

3. **Run development server**:
   ```bash
   npm run dev
   ```
   Open [http://localhost:3000](http://localhost:3000) to view the clinician portal.

4. **Compile production build**:
   ```bash
   npm run build
   ```
   The build will compiles clean Static HTML/CSS assets with Next.js Standalone Docker configurations.

5. **Type validation**:
   ```bash
   npx tsc --noEmit
   ```
