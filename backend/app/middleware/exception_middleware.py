from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from app.exceptions.clinical_exceptions import ClinicalException
from app.core.logging.logger import logger

class ExceptionHandlingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        try:
            return await call_next(request)
        except ClinicalException as exc:
            # Handle structured clinical exceptions
            logger.warn(
                "Clinical domain exception intercepted",
                path=request.url.path,
                error=exc.message,
                status_code=exc.status_code
            )
            return JSONResponse(
                status_code=exc.status_code,
                content={
                    "error": exc.__class__.__name__,
                    "message": exc.message,
                    "success": False
                }
            )
        except Exception as exc:
            # Catch all other unhandled internal server exceptions
            logger.error(
                "Unhandled system exception intercepted",
                path=request.url.path,
                error=str(exc),
                exc_info=True
            )
            return JSONResponse(
                status_code=500,
                content={
                    "error": "InternalServerError",
                    "message": "An unexpected internal server error occurred.",
                    "success": False
                }
            )
        
