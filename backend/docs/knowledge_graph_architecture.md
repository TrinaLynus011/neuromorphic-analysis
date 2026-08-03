# Clinical Knowledge Graph (CKG) & Reasoning Engine - Technical Architecture

This document describes the design, implementation, and clinical reasoning workflows of the **Clinical Knowledge Graph (CKG)** within the NeuCareFlow continuous post-discharge platform.

---

## 1. Knowledge Graph Architecture Diagram

```mermaid
graph TD
    subgraph Client Layer
        A[Next.js Clinician Portal]
    end

    subgraph API Gateway
        B[FastAPI /api/v1/graph Router]
    end

    subgraph Graph Core Logic
        C[GraphService]
        D[ClinicalReasoningEngine]
        E[GraphAnalyticsEngine]
        F[KGExplainabilityLinker]
    end

    subgraph Abstraction Layer
        G[GraphRepository Interface]
        H[SQLAlchemyGraphRepository]
        I[Neo4jGraphRepository]
    end

    subgraph Database Layer
        J[(PostgreSQL / TimescaleDB)]
        K[(Neo4j Graph Database)]
    end

    A -->|HTTP Rest / JSON| B
    B --> C
    B --> D
    B --> E
    B --> F
    C --> G
    D --> G
    E --> G
    F --> G
    G -->|Postgres Driver| H
    G -->|Bolt Protocol| I
    H --> J
    I --> K
```

---

## 2. Ontology Schema Diagram

The CKG defines a strict semantic validation model. Nodes and relationships must conform to the ontology registry constraints to maintain logical integrity.

```mermaid
classDiagram
    class Patient {
        String name
        int age
        String gender
    }
    class Diagnosis {
        String code
        String system
    }
    class Vital {
        double value
        String unit
        DateTime recorded_at
    }
    class LabResult {
        double value
        String unit
        String flag
    }
    class Medication {
        String dosage
        String frequency
    }
    class Recommendation {
        String priority
        String clinical_rationale
    }
    class ClinicalEvent {
        String event_type
        String severity
        DateTime recorded_at
    }

    Patient --> Diagnosis : HAS_DIAGNOSIS
    Patient --> Medication : HAS_MEDICATION
    Patient --> Vital : HAS_VITAL
    Patient --> LabResult : HAS_LAB_RESULT
    Patient --> ClinicalEvent : HAS_EVENT
    Patient --> Recommendation : HAS_RECOMMENDATION
    
    ClinicalEvent --> ClinicalEvent : FOLLOWED_BY
    Medication --> Patient : CONTRAINDICATES
    Vital --> Diagnosis : WORSENS / INDICATES
    Medication --> Diagnosis : IMPROVES
```

---

## 3. Entity Relationship Diagram

The knowledge graph data maps to the physical relational database schema in PostgreSQL/TimescaleDB under the following structures:

```
+------------------------------------+          +------------------------------------+
|        future_kg_nodes             |          |        future_kg_edges             |
+------------------------------------+          +------------------------------------+
| id (UUID, PK)                      |<----+    | id (UUID, PK)                      |
| node_type (VARCHAR(50), NOT NULL)  |     +----| source_node_id (UUID, FK, NOT NULL)|
| name (VARCHAR(150), NOT NULL, UNIQUE)|   +----| target_node_id (UUID, FK, NOT NULL)|
| properties (JSON, NULLABLE)        |     |    | edge_type (VARCHAR(50), NOT NULL)  |
| created_at (TIMESTAMP, NOT NULL)   |     |    | weight (DOUBLE, NOT NULL)          |
+------------------------------------+     |    +------------------------------------+
                                           |
                                           +-----------------------------------------+
```

---

## 4. Clinical Reasoning Pipeline

```
[Wearables Telemetry]
        │
        ▼
[SNN Inference Model] ───► [SHAP Explainer Engine] (Feature importances)
                                 │
                                 ▼
   ┌─────────────────────────────┴─────────────────────────────┐
   ▼                                                           ▼
[CKG Patient Synchronizer]                          [KGExplainabilityLinker]
   │                                                           │
   ▼                                                           ▼
[Semantic Subgraph Nodes]                           [SHAP Feature-to-Node Maps]
   │                                                           │
   └─────────────────────────────┬─────────────────────────────┘
                                 │
                                 ▼
                    [ClinicalReasoningEngine]
                     (BFS & Path Traversals)
                                 │
                                 ▼
              [Logical Reasoning Chains & Evidence Paths]
```

---

## 5. Graph Query & Path Traversal Guide

The CKG API layer translates pattern searches to native Cypher (for Neo4j) or BFS pathfinding queries (for SQLAlchemy):

### Patient Journey Subgraph Extraction
Extracts a patient's historical medical timeline, wearable readings, and recommendations up to 2 hops away.
```cypher
MATCH (p:ClinicalNode {name: $patient_uuid})-[r*0..2]-(n:ClinicalNode)
RETURN p, r, n
```

### Shortest Path Analysis (Evidence Tracing)
Traces how a patient's vital reading relates to a specific guideline recommendation.
```cypher
MATCH p=shortestPath(
  (start:ClinicalNode {id: $source_id})-[*..5]->(end:ClinicalNode {id: $target_id})
)
RETURN p
```

---

## 6. Developer Integration Guide

### Configuration
Toggle between graph engines by adjusting settings:
- **SQLAlchemy (PostgreSQL fallback)**: Enabled automatically in local/development environments.
- **Neo4j Production Driver**: Enabled when `NEO4J_URI` is configured (defaults to port `7687` Bolt connection).

### Endpoint Quick Reference
- **Sync Patient CKG**: `GET /api/v1/graph/patient/{patient_id}`
- **Get Reasoning Justification**: `GET /api/v1/graph/reasoning/{patient_id}`
- **Neighborhood Subgraph**: `GET /api/v1/graph/subgraph/{patient_id}`
- **Degree Centrality**: `GET /api/v1/graph/analytics/centrality`
- **Jaccard Similarity Check**: `GET /api/v1/graph/analytics/similar-patients/{patient_id}`

---

## 7. Research Notes: Neuro-Symbolic Post-Discharge Care

Modern clinical AI frameworks often struggle with black-box predictions. In the **Continuous Post-Discharge Clinical Intelligence (CPCI)** framework, we combine:
1. **Connectionist AI (SNN)**: Spiking Neural Networks capture complex, high-frequency temporal vital patterns to predict readmission risks.
2. **Symbolic AI (CKG)**: The Clinical Knowledge Graph codifies static clinical knowledge, medical guidelines (Sepsis, Congestive Heart Failure protocols), and logical constraints.

By mapping SNN predictions and SHAP feature importance vectors to CKG nodes, the **Clinical Reasoning Engine** generates clinically valid explanations (e.g., contraindications, worsening trends) along traversed path graphs, making recommendations transparent and auditable for medical practitioners.
