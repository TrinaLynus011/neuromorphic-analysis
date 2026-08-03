import time
import uuid
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from app.core.logging.logger import logger

class ObservabilityMiddleware(BaseHTTPMiddleware):
    """Structured Logging, Tracing, and Latency Monitoring HTTP Middleware."""
    
    async def dispatch(self, request: Request, call_next):
        # 1. Resolve or generate correlation request ID
        request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
        
        # Attach request ID to contextual thread storage or pass down context
        request.state.request_id = request_id
        
        start_time = time.perf_counter()
        
        logger.info(
            "HTTP Request Received",
            method=request.method,
            path=request.url.path,
            request_id=request_id,
            client_host=request.client.host if request.client else None
        )

        # Placeholders for distributed tracing span start (OpenTelemetry)
        # trace_parent = request.headers.get("traceparent")
        # span = start_otel_span(trace_parent, request.url.path)
        
        try:
            response = await call_next(request)
            duration_ms = (time.perf_counter() - start_time) * 1000
            
            # Attach Request-ID to response header
            response.headers["X-Request-ID"] = request_id
            response.headers["X-Process-Time-MS"] = f"{duration_ms:.2f}"
            
            # Placeholders for Prometheus metrics recording
            # prometheus_request_counter.inc(method=request.method, status=response.status_code)
            # prometheus_latency_histogram.observe(duration_ms)

            logger.info(
                "HTTP Request Completed",
                method=request.method,
                path=request.url.path,
                status_code=response.status_code,
                duration_ms=round(duration_ms, 2),
                request_id=request_id
            )
            return response
            
        except Exception as exc:
            duration_ms = (time.perf_counter() - start_time) * 1000
            logger.error(
                "HTTP Request Failed",
                method=request.method,
                path=request.url.path,
                error=str(exc),
                duration_ms=round(duration_ms, 2),
                request_id=request_id,
                exc_info=True
            )
            raise
