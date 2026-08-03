# ADR-0001: NeuCareFlow Core Architectural Style and Tech Stack Choices

- **Status**: Approved
- **Deciders**: Lead Software Architect, DevOps Lead, AI Principal Engineer
- **Date**: 2026-07-07

---

## Context
NeuCareFlow must support continuous hospital readmission predictions based on real-time clinical data streams. In addition, it must scale dynamically to accommodate future integrations like Spiking Neural Networks (SNNs), Digital Twins, Federated Learning, and Knowledge Graphs without requiring system-wide rewrites or database migrations.

---

## Decision
We chose the following core structural patterns:

1. **Monorepo Repository Pattern**: Co-locate all microservices (`apps/`) and shared modules (`libs/`) to keep message contracts (Protobuf definitions) synchronized in version history.
2. **Clean Architecture (Hexagonal)**: Structure code inside microservices into distinct layers: Domain, Application, Infrastructure, and Presentation. Business entities remain decoupled from the DB or framework.
3. **Event-Driven Messaging (Kafka)**: Decoupled ingest pipelines communicate asynchronously. Slow systems (Explainability calculations) do not block fast systems (Ingestion / Inference).
4. **Polyglot Database Storage**:
   - **PostgreSQL**: For core transactional patient records and audit trails.
   - **TimescaleDB**: For high-volume physiological vitals monitoring.
   - **Neo4j**: For medical knowledge graphs and digital twin relations.
   - **pgvector**: For semantic embedding searches of clinical narratives.

---

## Consequences
- **Pros**:
  - Services can scale independently. GPU/TPU resource pools can be dedicated solely to the `inference-engine`.
  - Upgrading inference to run SNNs on neuromorphic hardware only impacts the `inference-engine` service and `neuromorphic-bridge` library.
  - Asynchronous explanations prevent web UI lag.
- **Cons**:
  - Slightly higher initial configuration overhead (multi-stage Docker builds, docker-compose orchestration, gRPC interface definitions).
  - Eventual consistency must be managed across PostgreSQL and Neo4j via Kafka event synchronizers.
