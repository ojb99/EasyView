"""Credential validation routes."""

from fastapi import APIRouter, HTTPException, Depends
from backend.models import JiraCredentialInput, GraphCredentialInput, ValidationResponse
from backend.services import CredentialService

router = APIRouter(prefix="/validate", tags=["credentials"])


def get_credential_service():
    """Dependency injection for CredentialService."""
    return CredentialService()


@router.post("/jira", response_model=ValidationResponse)
async def validate_jira(
    credential: JiraCredentialInput,
    service: CredentialService = Depends(get_credential_service)
):
    """
    Validate Jira API credentials.
    
    Args:
        credential: Jira domain and API key
        
    Returns:
        Validation result
    """
    try:
        is_valid = await service.validate_jira_credential(credential.domain, credential.api_key)
        
        if not is_valid:
            raise HTTPException(status_code=401, detail="Invalid Jira credentials")
        
        return {
            "status": "valid",
            "service": "jira",
            "message": "Jira credentials are valid"
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/graph", response_model=ValidationResponse)
async def validate_graph(
    credential: GraphCredentialInput,
    service: CredentialService = Depends(get_credential_service)
):
    """
    Validate Microsoft Graph API credentials.
    
    Args:
        credential: Microsoft Graph access token
        
    Returns:
        Validation result
    """
    try:
        is_valid = await service.validate_graph_credential(credential.access_token)
        
        if not is_valid:
            raise HTTPException(status_code=401, detail="Invalid Graph credentials")
        
        return {
            "status": "valid",
            "service": "graph",
            "message": "Graph credentials are valid"
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
