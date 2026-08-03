# Neuromorphic Bridge Library

A shared library providing core abstractions for data-to-spike encoding and Spiking Neural Network (SNN) hardware abstraction layers.

## Core Modules

### 1. Encoders (`libs/neuromorphic-bridge/src/encoders/`)
Converts continuous physiological vitals into spike trains:
- **RateEncoder**: Map signal intensity to frequency (poisson distribution).
- **LatencyEncoder**: Map signal intensity to spike time-step latency (earlier spike = higher value).
- **DeltaEncoder**: Emits spikes when the relative change in telemetry exceeds a threshold (excellent for event-driven biosensors).

### 2. SNN Simulator Interface (`libs/neuromorphic-bridge/src/simulator.py`)
Provides runtime wrappers for neuromorphic simulation packages:
- Supports Norse (PyTorch-based SNN).
- Supports SpikingJelly.

### 3. Hardware Abstraction Layer (`libs/neuromorphic-bridge/src/hal/`)
Drivers for physical neuromorphic accelerators:
- Exposes standard API to configure neural grids, load synaptic weights, and feed spike inputs to Intel Loihi 2 or SpiNNaker systems.
