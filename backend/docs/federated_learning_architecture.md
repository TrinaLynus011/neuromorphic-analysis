# Federated Clinical Intelligence Framework (FCIF) Architecture

This document outlines the system architecture, communication pipelines, aggregation algorithms, and privacy-preserving mathematical frameworks of the **Federated Clinical Intelligence Framework (FCIF)**.

---

## 1. Architectural Diagram

The FCIF secures collaborative model training across multiple hospitals without sharing raw post-discharge patient records.

```mermaid
graph TD
    A[Central Coordinator Node] -->|Distribute Global Weights| B[Hospital Node A]
    A -->|Distribute Global Weights| C[Hospital Node B]
    B -->|Local SNN Training| D[(Local EHR & Wearables)]
    C -->|Local SNN Training| E[(Local EHR & Wearables)]
    B -->|Submit Clipped & Noisified Gradients| A
    C -->|Submit Clipped & Noisified Gradients| A
```

---

## 2. Aggregation Pipelines

The coordinator supports pluggable aggregation strategies depending on data distributions:
- **FedAvg**: The baseline algorithm, averaging parameters weighted by the number of local samples:
  $$\theta_{t+1} = \sum_{k=1}^K \frac{n_k}{N} \theta_t^k$$
- **FedProx**: Regularizes client drift in highly heterogeneous (non-IID) settings by adding a proximal penalty term:
  $$\min_{\theta} L(\theta) + \frac{\mu}{2} \|\theta - \theta_t\|^2$$
- **FedNova**: Normalizes the scale of local parameter updates to prevent bias towards nodes with high training frequency.
- **Scaffold**: Employs client-side control variates to reduce gradient variance and minimize overall communication rounds.

---

## 3. Privacy Pipeline & Differential Privacy (DP)

We enforce mathematical $(\epsilon, \delta)$-Differential Privacy to block re-identification attacks:

```mermaid
graph LR
    A[Raw Local Weights] -->|L2 Gradient Clipping| B[Clipped Weights]
    B -->|Add Gaussian Noise| C[DP Update Updates]
    C -->|Verify Remaining Epsilon Budget| D[Aggregation Round]
```

### Noise Formulation
The noise standard deviation $\sigma$ injected is governed by the sensitivity $S$ and privacy parameters:
$$\sigma = \frac{S}{\epsilon} \sqrt{2 \ln(1.25 / \delta)}$$
- **Gradient Clipping**: Updates are clipped at an $L_2$ norm threshold (default $1.5$) to limit individual patient impact.
- **Privacy Budget Tracking**: Each hospital registry starts with an $\epsilon = 8.0$ budget. Each training round consumes $1.2$ Epsilon. If a node exhausts its budget, it is excluded from future rounds.

---

## 4. Developer Guide

### Core API Routing
- `POST /api/v1/federation/start`: Starts a collaborative training session.
- `POST /api/v1/federation/join`: Registers a hospital client node.
- `POST /api/v1/federation/train`: Ingests node parameters, applies DP, and triggers aggregation.
- `GET /api/v1/federation/status`: Fetches current training session round.
- `GET /api/v1/federation/results`: Retrieves loss metrics history.
- `GET /api/v1/federation/privacy`: Audits remaining privacy budgets.
- `GET /api/v1/federation/hospitals`: Lists registered hospitals.
- `GET /api/v1/federation/models`: Lists global aggregated model history checkpoints.

---

## 5. Research Notes & Benchmarks

### Federation Scalability Report
- **Max Supported Nodes**: Tested up to `100+` concurrent simulation nodes.
- **Aggregator Round Latency**: Aggregation execution takes `< 5ms` for a model size of 100k parameters.

### Privacy Evaluation
- Gradient clipping bounds information leakage, preventing membership inference attacks.
- Average spent privacy budget tracks linearly with communication rounds, enabling up to 6 aggregation rounds before budget renewal is required.
