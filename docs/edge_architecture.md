# Distributed Clinical Edge Intelligence (DCEI) Architecture

The Distributed Clinical Edge Intelligence (DCEI) Framework enables local clinical decision-making, offline event routing, and digital twin synchronization across hospitals, home care environments, and emergency responders.

## Edge Core Runtime Architecture

```mermaid
graph TD
    subgraph "Distributed Edge Node (Smartphone / Bedside Monitor)"
        Ingest[Vitals & Sensor Streams] --> EP[Edge Event Processor]
        EP -->|Offline Queue| DB[(Offline SQLite/Cache DB)]
        EP -->|Trigger Inference| IS[Inference Scheduler]
        IS -->|Run TinyML model| TM[TinyML Engines: TFLite, ONNX, OpenVINO]
        IS -->|Local Explainability| SHAP[SHAP Explainability Wrapper]
        IS -->|Local Rules| OD[Offline Decision Support]
        
        EM[Edge Energy Manager] -->|Monitor Battery| IS
        EM -->|Toggle Power Saving| Ingest
    end

    subgraph "Hospital Infrastructure"
        HS[Hospital Sync Server]
    end

    subgraph "Cloud Layer"
        CS[Cloud Gateway Server]
        DT[Digital Twin Core Service]
    end

    DB -->|Deferred Sync| SE[Synchronization Service]
    SE -->|BLE / Wi-Fi / 5G| HS
    SE -->|BLE / Wi-Fi / 5G| CS
    CS --> DT
```

---

## Device Topology and Capability Matrix

The DCEI Framework dynamically determines capabilities and scheduling options based on the edge node device profile:

| Device Class | Frameworks | Battery Constrained | Connectivity | SHAP Explainability | Local KG Query |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Wearables / Sensor Bands** | TensorFlow Lite | Yes | BLE | No | No |
| **Smartwatches** | TFLite, ONNX | Yes | Wi-Fi / BLE | No | No |
| **Smartphones / Tablets** | TFLite, ONNX | Yes | 5G / Wi-Fi | Yes | Yes |
| **Hospital Bedside Monitors**| TFLite, ONNX, OpenVINO | No | Ethernet / Wi-Fi | Yes | Yes |
| **Embedded AI Gateways** | OpenVINO | No | Ethernet | Yes | Yes |

---

## Synchronization & Conflict Resolution Workflow

When connectivity drops, edge devices switch automatically to **Offline Mode**. 

```
[Edge Offline Mode Activation]
        │
        ├── Ingest event streams
        ├── Queue events in local OfflineEvents DB
        ├── Evaluate local Decision Support rules & TFLite model
        └── Defer cloud sync
        
[Connectivity Re-established]
        │
        ├── Trigger Synchronization POST /edge/sync
        ├── Run Conflict Detection (Sequence version / Timestamp clashes)
        └── Resolve conflicts using Clinical Priority Resolution:
                 CRITICAL (Emergency/Fall) > HIGH (Tachycardia) > WARNING (Missed Med) > INFO (Vitals Log)
                 (If severity levels are equal, apply Last-Write-Wins)
```

---

## Energy Optimization & Power Saving Modes

To ensure medical monitoring devices do not fail due to battery depletion, the energy scheduler dynamically throttles execution rates:

1. **NORMAL Mode (Battery > 35%)**:
   - Full streaming vitals ingestion.
   - High frequency model inference and full SHAP attributions.
2. **POWER_SAVING Mode (Battery 15% - 35%)**:
   - Adaptive scheduling: Reduce sensor polling rate by 50%.
   - Disable local SHAP explanations; fallback to lightweight TFLite model.
   - Defer bulk telemetry sync; upload only clinical alerts.
3. **CRITICAL_SUSPEND Mode (Battery < 15% or Temperature > 45°C)**:
   - Sleep mode active 95% of the time.
   - Defer all routine inferences and logs.
   - Route and transmit **EMERGENCY (Fall/Cardiac Arrest)** alerts only.
