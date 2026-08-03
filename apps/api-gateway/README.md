# API Gateway / BFF

The API Gateway acts as the single point of entry for the frontend client, translating HTTP/WebSocket protocols into internal microservice gRPC requests and subscribing to Kafka event loops.

## Configured Runtimes
- **HTTP/REST Port**: `8080` (Endpoints documented in `docs/api/openapi-gateway.yaml`)
- **gRPC BFF Port**: `50051`
- **WebSocket Endpoint**: `/api/v1/patients/monitor`

## Responsibilities
1. **Request Routing**: Redirect requests to corresponding backend services.
2. **Protocol Translation**: Translates REST requests to internal gRPC payloads.
3. **Real-time Synchronization**: Streams new prediction and recommendation events to the dashboard UI using WebSockets.
4. **Auth & Rate Limiting**: Validates clinical access tokens and enforces connection limits to secure Patient Health Information (PHI).
