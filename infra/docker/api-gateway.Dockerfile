# --- Build Stage ---
FROM golang:1.21-alpine AS builder

WORKDIR /app

# Install build dependencies
RUN apk add --no-cache git ca-certificates

# Copy dependency manifests
COPY apps/api-gateway/go.mod apps/api-gateway/go.sum ./
RUN go mod download

# Copy source code
COPY apps/api-gateway/src/ ./src/
COPY libs/core-domain/ ../libs/core-domain/
COPY libs/event-schemas/ ../libs/event-schemas/

# Build static binary
RUN CGO_ENABLED=0 GOOS=linux GOARCH=amd64 go build -ldflags="-w -s" -o api-gateway ./src/main.go

# --- Runtime Stage ---
FROM alpine:3.19

WORKDIR /app

# Add non-root system user for security
RUN addgroup -S appgroup && adduser -S appuser -G appgroup

# Copy CA certs and static binary
COPY --from=builder /etc/ssl/certs/ca-certificates.crt /etc/ssl/certs/
COPY --from=builder /app/api-gateway .

# Expose ports: 8080 (HTTP Gateway) & 50051 (gRPC BFF)
EXPOSE 8080 50051

USER appuser

ENTRYPOINT ["./api-gateway"]
