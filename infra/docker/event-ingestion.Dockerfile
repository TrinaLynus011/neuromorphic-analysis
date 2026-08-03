# --- Build Stage ---
FROM golang:1.21-alpine AS builder

WORKDIR /app

RUN apk add --no-cache git ca-certificates

COPY apps/event-ingestion/go.mod apps/event-ingestion/go.sum ./
RUN go mod download

COPY apps/event-ingestion/src/ ./src/
COPY libs/core-domain/ ../libs/core-domain/
COPY libs/event-schemas/ ../libs/event-schemas/

RUN CGO_ENABLED=0 GOOS=linux GOARCH=amd64 go build -ldflags="-w -s" -o event-ingestion ./src/main.go

# --- Runtime Stage ---
FROM alpine:3.19

WORKDIR /app

RUN addgroup -S appgroup && adduser -S appuser -G appgroup

COPY --from=builder /etc/ssl/certs/ca-certificates.crt /etc/ssl/certs/
COPY --from=builder /app/event-ingestion .

EXPOSE 8081

USER appuser

ENTRYPOINT ["./event-ingestion"]
