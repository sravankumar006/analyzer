from typing import Optional
from uuid import UUID
import jwt
from jwt import PyJWKClient
from pydantic import BaseModel
from fastapi import Depends, HTTPException, Security, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.config import settings


class AuthenticatedUser(BaseModel):
    id: UUID
    email: Optional[str] = None
    role: str = "student"


security_scheme = HTTPBearer(auto_error=False)

# Cached JWKS client
_jwks_client: Optional[PyJWKClient] = None

def get_jwks_client() -> Optional[PyJWKClient]:
    global _jwks_client
    if _jwks_client is None and settings.jwks_url:
        _jwks_client = PyJWKClient(settings.jwks_url, cache_keys=True, max_cached_keys=16)
    return _jwks_client


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Security(security_scheme),
    jwks_client: Optional[PyJWKClient] = Depends(get_jwks_client)
) -> AuthenticatedUser:
    """
    Validates Supabase JWT using JWKS or symmetric secret.
    In local development without Supabase credentials configured, allows a mock header or dummy dev user.
    """
    if credentials is None:
        if settings.ENVIRONMENT == "development":
            # Development fallback user
            return AuthenticatedUser(
                id=UUID("00000000-0000-0000-0000-000000000001"),
                email="dev.student@catintelligence.local",
                role="admin"
            )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication token is missing",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = credentials.credentials

    # Method 1: JWKS Verification (Asymmetric)
    if jwks_client:
        try:
            signing_key = jwks_client.get_signing_key_from_jwt(token)
            payload = jwt.decode(
                token,
                signing_key.key,
                algorithms=["RS256", "ES256"],
                audience="authenticated",
                options={"verify_exp": True}
            )
            return AuthenticatedUser(
                id=UUID(payload["sub"]),
                email=payload.get("email"),
                role=payload.get("user_metadata", {}).get("role", "student")
            )
        except Exception:
            pass  # Fallback to secret verification if configured

    # Method 2: Symmetric JWT Secret Verification
    if settings.SUPABASE_JWT_SECRET:
        try:
            payload = jwt.decode(
                token,
                settings.SUPABASE_JWT_SECRET,
                algorithms=["HS256"],
                audience="authenticated",
                options={"verify_exp": True}
            )
            return AuthenticatedUser(
                id=UUID(payload["sub"]),
                email=payload.get("email"),
                role=payload.get("user_metadata", {}).get("role", "student")
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"Invalid authentication token: {str(e)}",
                headers={"WWW-Authenticate": "Bearer"},
            )

    # In development if neither is configured, decode without verification for test harness
    if settings.ENVIRONMENT == "development":
        try:
            unverified_payload = jwt.decode(token, options={"verify_signature": False})
            sub = unverified_payload.get("sub", "00000000-0000-0000-0000-000000000001")
            return AuthenticatedUser(
                id=UUID(sub),
                email=unverified_payload.get("email", "dev@catintelligence.local"),
                role=unverified_payload.get("role", "student")
            )
        except Exception:
            return AuthenticatedUser(
                id=UUID("00000000-0000-0000-0000-000000000001"),
                email="dev.student@catintelligence.local",
                role="admin"
            )

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="JWT verification failed: No JWKS endpoint or secret configured",
        headers={"WWW-Authenticate": "Bearer"},
    )
