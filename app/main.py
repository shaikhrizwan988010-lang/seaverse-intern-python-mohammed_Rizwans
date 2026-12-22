import logging

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.config import LOG_LEVEL
from app.database import Base, engine
from app.routers.listings import router as listing_router
#configuring logging system
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL.upper(), logging.INFO),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="ZameenIQ API", description="ZameenIQ Listings Service")
app.include_router(listing_router)

#what error cause during listing 
def error_response(code: int, message: str, details: list | None = None) -> JSONResponse:
    return JSONResponse(
        status_code=code,
        content={
            "error": {
                "code": code,
                "message": message,
                "details": details or [],
            }
        },
    )


@app.exception_handler(HTTPException)
def http_exception_handler(request: Request, exc: HTTPException):
    logger.warning(
        "%s %s -> %s: %s",
        request.method,
        request.url.path,
        exc.status_code,
        exc.detail,
    )
    return error_response(exc.status_code, str(exc.detail))


@app.exception_handler(RequestValidationError)
def validation_exception_handler(request: Request, exc: RequestValidationError):
    details = [
        {
            "field": ".".join(str(part) for part in err["loc"]),
            "reason": err["msg"],
        }
        for err in exc.errors()
    ]
    logger.warning(
        "%s %s -> 422 Validation failed (%d errors)",
        request.method,
        request.url.path,
        len(details),
    )
    return error_response(422, "Validation failed", details)


@app.exception_handler(Exception)
def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception("Unexpected error on %s %s", request.method, request.url.path)
    return error_response(500, "Internal server error")


@app.get("/health")
def health():
    return {"status": "ok"}