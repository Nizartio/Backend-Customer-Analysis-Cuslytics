from fastapi import Security, HTTPException, status
from fastapi.security.api_key import APIKeyHeader
from app.config import settings

api_key_header = APIKeyHeader(name="X-Admin-Key", auto_error=False)

def verify_admin_access(api_key: str = Security(api_key_header)) -> bool:
    """
    SRS FR-018 / NFR-05: Basic protection for administrative operations (training / exporting).
    In local demo mode, requests without the header are allowed; if provided, it must match ADMIN_API_KEY.
    """
    if api_key and api_key != settings.ADMIN_API_KEY:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid administrative access key."
        )
    return True
