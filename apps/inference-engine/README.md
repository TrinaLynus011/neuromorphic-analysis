# Inference Engine Service

This service executes predictions on clinical telemetry data to assess hospital readmission risk.

## Interface
Exposes a gRPC interface on port `50052` defined by the core schemas. It also subscribes asynchronously to windowed vital observation events from Kafka.

### gRPC Endpoint Specification
```protobuf
service InferenceService {
  rpc PredictReadmission (PredictionRequest) returns (PredictionResponse);
  rpc StreamPredictReadmission (stream ObservationStream) returns (stream PredictionResponse);
}
```

## Abstract Model Interface
Models are loaded dynamically from the registry and must implement:
1. `load_model(model_path: str) -> None`
2. `predict(features: FeatureSet) -> PredictionResult`
3. `explain_relevance(features: FeatureSet) -> FeatureImportance`

This abstraction allows standard models (e.g. XGBoost, LSTM) and Spiking Neural Network (SNN) models to be executed interchangeably.

## Future Neuromorphic Hook
To replace classical models with SNN inference:
1. Load SNN model weights using Norse or SpikingJelly frameworks.
2. Utilize `libs/neuromorphic-bridge` to translate incoming patient telemetry arrays into spiking time-series.
3. Propagate spike trains through the model and decode output firing activity into risk probabilities.
