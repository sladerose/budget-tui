from typing import Annotated
from fastapi import Header, HTTPException, status, Depends
from app.core.config import settings

def api_key_auth(x_api_key: Annotated[str | None, Header()] = None):
    if not x_api_key or x_api_key != settings.API_KEY:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Could not validate API key"
        )
    return x_api_key
