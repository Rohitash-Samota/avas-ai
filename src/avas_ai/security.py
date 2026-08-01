from hmac import compare_digest

from fastapi import Header, HTTPException, Request, status

from .config import Settings


def request_settings(request: Request) -> Settings:
    return request.app.state.settings


def require_service_key(request: Request, x_service_key: str | None = Header(default=None)) -> None:
    expected = request_settings(request).service_key_value
    if expected is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Service authentication is not configured",
        )
    if x_service_key is None or not compare_digest(x_service_key, expected):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid service credentials",
        )
