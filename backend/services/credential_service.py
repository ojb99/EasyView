"""Credential service - credential management and validation."""

import base64
from typing import Optional
from backend.database import CredentialRepository
from core.jira_client import JiraClient
from core.graph_client import MSGraphClient


class CredentialService:
    """Service for credential management and validation."""
    
    @staticmethod
    def save_credential(service: str, api_key: str):
        """Save credential for a service (encrypted in production)."""
        # For now, store as plaintext. In production, use Fernet encryption
        encrypted_key = CredentialService._encrypt(api_key)
        CredentialRepository.save(service, encrypted_key)
    
    @staticmethod
    def get_credential(service: str) -> Optional[str]:
        """Get credential for a service."""
        encrypted_key = CredentialRepository.get_by_service(service)
        if encrypted_key:
            return CredentialService._decrypt(encrypted_key)
        return None
    
    @staticmethod
    def delete_credential(service: str):
        """Delete credential for a service."""
        CredentialRepository.delete(service)
    
    @staticmethod
    def list_credentials() -> list:
        """List all saved credential services."""
        return CredentialRepository.list_all()
    
    @staticmethod
    async def validate_jira_credential(domain: str, api_key: str) -> bool:
        """Validate Jira credentials."""
        client = JiraClient(api_key, domain)
        return await client.validate_connection()
    
    @staticmethod
    async def validate_graph_credential(access_token: str) -> bool:
        """Validate Microsoft Graph credentials."""
        client = MSGraphClient(access_token)
        return await client.validate_connection()
    
    @staticmethod
    def _encrypt(plaintext: str) -> str:
        """Encrypt credential (simple base64 for now, upgrade to Fernet later)."""
        return base64.b64encode(plaintext.encode()).decode()
    
    @staticmethod
    def _decrypt(ciphertext: str) -> str:
        """Decrypt credential (simple base64 for now, upgrade to Fernet later)."""
        return base64.b64decode(ciphertext.encode()).decode()
