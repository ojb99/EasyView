"""Microsoft Graph API client for fetching shift data."""

import httpx
from typing import Optional


class MSGraphClient:
    """Client for Microsoft Graph API interactions."""
    
    def __init__(self, access_token: str):
        self.access_token = access_token
        self.base_url = "https://graph.microsoft.com/v1.0"
        self.headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }
    
    async def validate_connection(self) -> bool:
        """
        Test the Graph API connection with a simple /me request.
        
        Returns:
            True if connection is valid, False otherwise
        """
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/me",
                    headers=self.headers,
                    timeout=10
                )
                return response.status_code == 200
        except Exception as e:
            print(f"Graph API validation error: {e}")
            return False
    
    async def get_available_staff(self, team_id: str) -> int:
        """
        Fetch the number of available staff for a team.
        
        Args:
            team_id: Microsoft Teams team ID
            
        Returns:
            Count of available staff members
        """
        try:
            async with httpx.AsyncClient() as client:
                # This is a simplified example; actual implementation would query Shifts
                response = await client.get(
                    f"{self.base_url}/teams/{team_id}/channels",
                    headers=self.headers,
                    timeout=10
                )
                if response.status_code == 200:
                    # Parse and return available staff count
                    # Actual logic depends on your Shifts API structure
                    return 0
        except Exception as e:
            print(f"Error fetching staff: {e}")
            return 0
