# Neuromorphic Computing & SNN Integration Blueprint

This document details how NeuCareFlow integrates neuromorphic processors (e.g., Intel Loihi 2) and Spiking Neural Network (SNN) simulations without requiring architectural redesign.

---

## 1. Data-to-Spike Encoding Pipeline

Neuromorphic computing processes information in discrete spikes over time rather than continuous real-value matrices. Continuous telemetry events consumed from the Kafka `patient-telemetry` topic must be encoded into spike trains.

```text
Continuous Signal (e.g. ECG) ──► [ Delta Encoder ] ──► Spike Train (01000100) ──► [ SNN Model ]
```

### Supported Encoders (`libs/neuromorphic-bridge/src/encoders/`)

#### A. Delta Encoding (Event-Driven)
Emits a positive spike if the change in signal value exceeds a threshold $\theta$, and a negative spike if it drops below $-\theta$. This matches biological receptor mechanics:
$$s(t) = \begin{cases} 
+1 & \text{if } x(t) - x(t_{last}) \ge \theta \\
-1 & \text{if } x(t) - x(t_{last}) \le -\theta \\
0 & \text{otherwise}
\end{cases}$$

#### B. Rate Encoding (Frequency-Driven)
Converts a real value $x \in [0, 1]$ into a Bernoulli process where the probability of a spike occurring at each time step $dt$ is proportional to the input value:
$$P(\text{spike at } t) = x(t)$$

---

## 2. Hardware Abstraction Layer (HAL) & Simulation Engine

We utilize a decoupled SNN runner inside the `inference-engine` service:

```text
                     ┌───────────────────────────────────┐
                     │     inference-engine Runtime      │
                     └─────────────────┬─────────────────┘
                                       │
                         Calls Model Wrapper Interface
                                       │
                      ┌────────────────┴────────────────┐
                      ▼                                 ▼
         ┌─────────────────────────┐       ┌──────────────────────────┐
         │   Simulation Backend    │       │     Hardware Backend     │
         │   (Norse / SpikingJelly)│       │  (Intel Loihi 2 / NxSDK) │
         └─────────────────────────┘       └──────────────────────────┘
```

1. **Simulation Mode**: Uses PyTorch-compatible Norse models. Synaptic dynamics are calculated step-by-step using Leaky Integrate-and-Fire (LIF) equations.
2. **Hardware Mode**: SNN network graph is compiled into Loihi neuromorphic cores via NxSDK. Continuous vital inputs are streamed via Loihi spike input channels, and output readmission risk spikes are gathered via output channels.

---

## 3. Preservation of Decoupled Architecture

No other service (web-dashboard, explainability, recommender) is aware of whether the underlying model is standard (e.g., Transformer, LSTM) or neuromorphic (SNN).
- **Inputs**: Read from Kafka `patient-vitals-windowed` as standard JSON/Protobuf observation messages.
- **Inference**: SNN runs in virtual time steps inside the `inference-engine`.
- **Outputs**: Emitted as a standard `PredictionEvent` containing a readmission risk float value ($0.0 - 1.0$), which is calculated by measuring the average firing rate of the SNN output neuron population over the simulation window.
