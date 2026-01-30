"""Authentication middleware (JWT validation - Phase 4)."""

from fastapi import Request
from fastapi.responses import JSONResponse
from datetime import datetime


async def jwt_auth_middleware(request: Request, call_next):
    """
    JWT authentication middleware (Phase 4).
    
    For now, this is a placeholder. In Phase 4, this will:
    1. Extract Bearer token from Authorization header
    2. Validate JWT token signature and expiration
    3. Attach user_id to request.state
    4. Return 401 if token is invalid or expired
    """
    
    # Phase 4: Implement JWT validation
    # auth_header = request.headers.get("Authorization")
    # if not auth_header:
    #     return JSONResponse({"error": "Unauthorized"}, status_code=401)
    # 
    # token = auth_header.replace("Bearer ", "")
    # try:
    #     user_id = verify_jwt_token(token)
    #     request.state.user_id = user_id
    # except:
    #     return JSONResponse({"error": "Invalid token"}, status_code=401)
    
    response = await call_next(request)
    return response
