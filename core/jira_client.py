"""Jira API client for fetching and validating issues."""

import httpx
from typing import Optional, List, Dict


class JiraClient:
    """Client for Jira API interactions."""
    
    def __init__(self, api_key: str, domain: str = ""):
        """
        Initialize Jira client.
        
        Args:
            api_key: Jira API token (base64 encoded email:token)
            domain: Jira domain (e.g., 'mycompany.atlassian.net')
        """
        self.api_key = api_key
        self.domain = domain
        self.base_url = f"https://{domain}/rest/api/3" if domain else ""
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    async def validate_connection(self) -> bool:
        """
        Test the Jira API connection with a simple /myself request.
        
        Returns:
            True if connection is valid, False otherwise
        """
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/myself",
                    headers=self.headers,
                    timeout=10
                )
                return response.status_code == 200
        except Exception as e:
            print(f"Jira API validation error: {e}")
            return False
    
    async def get_open_issues(self, jql: str = "status = Open") -> List[Dict]:
        """
        Fetch open Jira issues.
        
        Args:
            jql: JQL query string (default: all open issues)
            
        Returns:
            List of issue dictionaries
        """
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/search",
                    headers=self.headers,
                    params={"jql": jql, "maxResults": 100},
                    timeout=10
                )
                if response.status_code == 200:
                    return response.json().get("issues", [])
        except Exception as e:
            print(f"Error fetching issues: {e}")
        return []
