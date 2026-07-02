from fastapi import Header, HTTPException, status

from src.core.settings import settings


def verify_admin_api_key(x_admin_api_key: str = Header(..., alias="X-Admin-API-Key")) -> None:
    if x_admin_api_key != settings.ADMIN_API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid admin API key",
        )
