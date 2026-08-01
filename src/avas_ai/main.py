import logging
from contextlib import asynccontextmanager
from uuid import uuid4

from fastapi import Depends, FastAPI, Request, Response, status
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse

from . import __version__
from .config import Settings, get_settings
from .models import RankRequest, RankResponse
from .ranking import rank_candidates
from .security import require_service_key


def create_app(settings: Settings | None = None) -> FastAPI:
    configured = settings or get_settings()
    logging.basicConfig(
        level=getattr(logging, configured.log_level.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        logging.getLogger("avas_ai").info(
            "service_started environment=%s algorithm=%s",
            configured.environment,
            configured.algorithm_version,
        )
        yield

    app = FastAPI(
        title="AVAS AI",
        version=__version__,
        docs_url=None if configured.environment == "production" else "/docs",
        redoc_url=None,
        lifespan=lifespan,
    )
    app.state.settings = configured
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=configured.hosts)

    @app.middleware("http")
    async def request_context(request: Request, call_next):
        supplied = request.headers.get("X-Request-ID", "").strip()
        request_id = supplied if 0 < len(supplied) <= 120 else str(uuid4())
        request.state.request_id = request_id
        response: Response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        return response

    @app.get("/health/live", tags=["health"])
    async def live() -> dict[str, str]:
        return {"status": "UP", "service": "avas-ai", "version": __version__}

    @app.get("/health/ready", tags=["health"])
    async def ready() -> Response:
        if configured.service_key_value is None:
            return JSONResponse(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                content={"status": "DOWN", "reason": "service authentication is not configured"},
            )
        return JSONResponse(
            content={"status": "UP", "algorithmVersion": configured.algorithm_version}
        )

    @app.get("/api/v1/status", tags=["system"])
    async def service_status() -> dict[str, str]:
        return {
            "status": "UP",
            "service": "avas-ai",
            "version": __version__,
            "algorithmVersion": configured.algorithm_version,
        }

    @app.post(
        "/api/v1/rank",
        response_model=RankResponse,
        dependencies=[Depends(require_service_key)],
        tags=["ranking"],
    )
    async def rank(request: Request, body: RankRequest) -> RankResponse:
        return RankResponse(
            request_id=request.state.request_id,
            tenant_id=body.tenant_id,
            project_id=body.project_id,
            context_version=body.context_version,
            algorithm_version=configured.algorithm_version,
            candidates=rank_candidates(body),
        )

    return app


app = create_app()
