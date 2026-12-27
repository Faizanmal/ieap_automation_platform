"""
FastAPI Dependency Injection

Provides reusable dependencies for:
- Authentication
- Authorization
- Database sessions
- Caching
- Rate limiting
"""

import logging

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import APIKeyHeader, HTTPAuthorizationCredentials, HTTPBearer

logger = logging.getLogger(__name__)


# Security schemes
bearer_scheme = HTTPBearer(auto_error=False)
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


async def get_request_id(request: Request) -> str:
    """Get request ID from request state"""
    return getattr(request.state, "request_id", "unknown")


async def get_token(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme)
) -> str | None:
    """Extract bearer token from request"""
    if credentials:
        return credentials.credentials
    return None


async def get_api_key(
    api_key: str | None = Depends(api_key_header)
) -> str | None:
    """Extract API key from request"""
    return api_key


async def get_db_session():
    """
    Get async PostgreSQL database session.
    """
    from database.connection import get_async_session

    async for session in get_async_session():
        yield session


async def get_current_user(
    token: str | None = Depends(get_token),
    api_key: str | None = Depends(get_api_key),
    db = Depends(get_db_session),
):
    """
    Get current authenticated user from JWT token or API key.

    Checks PostgreSQL first, falling back to in-memory AuthManager if needed.
    Returns user object or raises 401 if not authenticated.
    """
    from security.authentication import TokenType, User as AuthUser, get_auth_manager, verify_token

    auth_manager = get_auth_manager()

    # Try JWT token first
    if token:
        payload = verify_token(token, TokenType.ACCESS)
        if not payload:
            # Also try with env JWT_SECRET_KEY if different from default auth_manager
            import os
            env_secret = os.environ.get("JWT_SECRET_KEY")
            if env_secret and env_secret != auth_manager.jwt_handler.secret_key:
                from security.authentication import JWTHandler
                payload = JWTHandler(secret_key=env_secret).verify_token(token, TokenType.ACCESS)

        if payload:
            user_id = payload.get("sub")
            if user_id and db is not None:
                try:
                    from database.repositories import UserRepository
                    db_user = await UserRepository(db).get(user_id)
                    if db_user and db_user.is_active:
                        return AuthUser(
                            id=str(db_user.id),
                            email=db_user.email,
                            username=db_user.username,
                            hashed_password=db_user.hashed_password,
                            is_active=db_user.is_active,
                            is_verified=db_user.is_verified,
                            is_superuser=db_user.is_superuser,
                            roles=list(db_user.roles or ["user"]),
                            permissions=list(db_user.permissions or []),
                            tenant_id=db_user.tenant_id,
                            created_at=db_user.created_at,
                            last_login=db_user.last_login,
                        )
                except Exception as exc:
                    logger.warning(f"DB user lookup failed during auth: {exc}")

            user = auth_manager.get_user_by_id(user_id)
            if user and user.is_active:
                return user

    # Try API key
    if api_key:
        api_key_obj = auth_manager.api_key_manager.validate_api_key(api_key)
        if api_key_obj:
            user = auth_manager.get_user_by_id(api_key_obj.user_id)
            if user and user.is_active:
                return user

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or missing authentication credentials",
        headers={"WWW-Authenticate": "Bearer"}
    )


async def get_current_active_user(
    current_user = Depends(get_current_user)
):
    """Get current user and verify they are active"""
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is disabled"
        )
    return current_user


async def get_current_verified_user(
    current_user = Depends(get_current_active_user)
):
    """Get current user and verify email is confirmed"""
    if not current_user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Email verification required"
        )
    return current_user


async def get_current_superuser(
    current_user = Depends(get_current_active_user)
):
    """Get current user and verify they are superuser"""
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Superuser access required"
        )
    return current_user


def require_permission(permission: str):
    """
    Dependency factory for permission-based access control.
    
    Usage:
        @router.get("/models")
        async def list_models(
            user = Depends(require_permission("model:list"))
        ):
            ...
    """
    async def permission_checker(
        current_user = Depends(get_current_active_user)
    ):
        from security.authorization import Permission, get_rbac_manager

        rbac = get_rbac_manager()

        try:
            perm = Permission(permission)
        except ValueError:
            logger.error(f"Invalid permission: {permission}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Invalid permission configuration"
            )

        if not rbac.has_permission(
            current_user.roles,
            current_user.permissions,
            perm
        ):
            logger.warning(
                f"Permission denied: {permission} for user {current_user.id}"
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission denied: {permission}"
            )

        return current_user

    return permission_checker


def require_role(role: str):
    """
    Dependency factory for role-based access control.
    
    Usage:
        @router.get("/admin")
        async def admin_endpoint(
            user = Depends(require_role("admin"))
        ):
            ...
    """
    async def role_checker(
        current_user = Depends(get_current_active_user)
    ):
        if not current_user.is_superuser and role not in current_user.roles:
            logger.warning(
                f"Role required: {role} for user {current_user.id}"
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role required: {role}"
            )
        return current_user

    return role_checker


def require_any_role(roles: list[str]):
    """
    Dependency factory requiring any of the specified roles.
    """
    async def role_checker(
        current_user = Depends(get_current_active_user)
    ):
        if not any(role in current_user.roles for role in roles):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"One of these roles required: {', '.join(roles)}"
            )
        return current_user

    return role_checker


# Cache dependency (Redis)
async def get_cache():
    """
    Get async Redis cache client if configured and reachable.
    """
    import os
    try:
        import redis.asyncio as aioredis
        redis_url = os.environ.get("REDIS_URL", "redis://localhost:6379/0")
        return aioredis.from_url(redis_url, socket_connect_timeout=2)
    except Exception:
        return None


# Pagination dependency
class PaginationParams:
    """Common pagination parameters"""

    def __init__(
        self,
        page: int = 1,
        page_size: int = 20,
        max_page_size: int = 100
    ):
        if page < 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Page number must be >= 1"
            )
        if page_size < 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Page size must be >= 1"
            )

        self.page = page
        self.page_size = min(page_size, max_page_size)
        self.offset = (page - 1) * self.page_size
        self.limit = self.page_size


def get_pagination(
    page: int = 1,
    page_size: int = 20
) -> PaginationParams:
    """Get pagination parameters"""
    return PaginationParams(page=page, page_size=page_size)


# Optional authentication (for public endpoints that show more data when authenticated)
async def get_optional_user(
    token: str | None = Depends(get_token),
    api_key: str | None = Depends(get_api_key)
):
    """Get current user if authenticated, None otherwise"""
    try:
        from security.authentication import TokenType, get_auth_manager, verify_token

        auth_manager = get_auth_manager()

        if token:
            payload = verify_token(token, TokenType.ACCESS)
            if payload:
                user = auth_manager.get_user_by_id(payload.get("sub"))
                if user and user.is_active:
                    return user

        if api_key:
            api_key_obj = auth_manager.api_key_manager.validate_api_key(api_key)
            if api_key_obj:
                user = auth_manager.get_user_by_id(api_key_obj.user_id)
                if user and user.is_active:
                    return user
    except Exception:
        pass

    return None
