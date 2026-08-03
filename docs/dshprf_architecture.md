# Distributed Scalability, HPC & Resilience Framework (DSHPRF) Architecture

This document describes the design, implementation, and workflows of the DSHPRF framework in NeuCareFlow.

---

## 1. System Architecture Overview

DSHPRF provides container scaling, HPC sharded GPU inference pipelines, circuit breaker fault tolerance, and geo-replicated backup restorations.

```mermaid
graph TD
    subgraph "Compute Orchestration"
        CO[Orchestrator] -->|Auto-Healing Pods| CR[(Cluster Registry Table)]
        CO -->|Canary Traffic Splits| CR
    end

    subgraph "High-Performance Computing"
        HPC[HPC Engine] -->|Distributed GPU Inference| DB[(PostgreSQL Database)]
        HPC -->|Pipeline Parallel Streams| DB
    end

    subgraph "Resilience & DR"
        RM[Resilience Manager] -->|Circuit Breakers state| DB
        RM -->|Geo-Replication backups| BR[(Backup Registry)]
    end
```

---

## 2. Distributed Resource & Autoscaling

The **Autoscaling Service** polls CPU and queue backlogs.
- **Scale-Up Threshold**: Triggers when CPU exceeds **80%**, increasing replica counts dynamically to buffer peak clinical readmission checks.
- **Scale-Down Threshold**: Decreases replicas when CPU falls below **30%** to optimize cluster computing cost.
- Node failovers re-allocate task pods (ingest streams, SHAP explanations) dynamically to healthy clusters.

---

## 3. Fault Tolerance State Machine

The **Circuit Breaker** prevents cascading network failures when third-party hospital servers or EMR endpoints are sluggish:
- **CLOSED**: Requests flow normally. Failures increment error counts.
- **OPEN**: Triggered after **3 failures**, fast-failing requests instantly to preserve resources.
- **HALF_OPEN**: Probes endpoint health after a **10-second cooldown**. Succeeding requests close the circuit; failing ones open it again.
