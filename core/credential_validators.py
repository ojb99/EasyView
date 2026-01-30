"""Credential validation functions for MS Graph and Jira APIs."""

import requests
import json
from typing import Dict, Tuple


class MSGraphValidator:
    """Validates Microsoft Graph API credentials using OAuth 2.0 Client Credentials flow."""
    
    @staticmethod
    def validate_credentials(tenant_id: str, client_id: str, client_secret: str, team_id: str) -> Tuple[bool, str]:
        """
        Validate MS Graph credentials by attempting to get an access token.
        
        Args:
            tenant_id: Azure AD Tenant ID
            client_id: Azure AD Client ID (Application ID)
            client_secret: Azure AD Client Secret
            team_id: Microsoft Teams Team ID (optional, for validation we just need token)
            
        Returns:
            Tuple[bool, str]: (success, message)
        """
        try:
            # Step 1: Get access token using Client Credentials flow
            token_url = f"https://login.microsoftonline.com/{tenant_id}/oauth2/v2.0/token"
            
            payload = {
                "grant_type": "client_credentials",
                "client_id": client_id,
                "client_secret": client_secret,
                "scope": "https://graph.microsoft.com/.default"
            }
            
            headers = {
                "Content-Type": "application/x-www-form-urlencoded"
            }
            
            response = requests.post(
                token_url,
                data=payload,
                headers=headers,
                timeout=10
            )
            
            if response.status_code != 200:
                error_data = response.json()
                error_msg = error_data.get("error_description", "Token request failed")
                return False, f"❌ Token Error: {error_msg}"
            
            token_data = response.json()
            access_token = token_data.get("access_token")
            
            if not access_token:
                return False, "❌ No access token received"
            
            # Step 2: Verify token by calling Graph API /me endpoint
            graph_headers = {
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json"
            }
            
            me_response = requests.get(
                "https://graph.microsoft.com/v1.0/me",
                headers=graph_headers,
                timeout=10
            )
            
            if me_response.status_code != 200:
                return False, f"❌ Graph API Error: {me_response.status_code}"
            
            user_data = me_response.json()
            user_name = user_data.get("displayName", "Unknown User")
            
            # Step 3: Verify team_id if provided
            if team_id:
                team_response = requests.get(
                    f"https://graph.microsoft.com/v1.0/teams/{team_id}",
                    headers=graph_headers,
                    timeout=10
                )
                
                if team_response.status_code != 200:
                    return False, f"❌ Team ID not found or invalid"
                
                team_data = team_response.json()
                team_name = team_data.get("displayName", "Unknown Team")
                return True, f"✅ Connected as {user_name} to Team '{team_name}'"
            else:
                return True, f"✅ Credentials valid! Connected as {user_name}"
            
        except requests.exceptions.Timeout:
            return False, "❌ Request timeout - check your network"
        except requests.exceptions.ConnectionError:
            return False, "❌ Connection error - check your internet"
        except json.JSONDecodeError:
            return False, "❌ Invalid response from server"
        except Exception as e:
            return False, f"❌ Validation error: {str(e)}"


class JiraValidator:
    """Validates Jira API credentials using Basic Authentication."""
    
    @staticmethod
    def validate_credentials(jira_url: str, username: str, api_token: str, project_key: str) -> Tuple[bool, str]:
        """
        Validate Jira credentials by making a test API call.
        
        Args:
            jira_url: Jira instance URL (e.g., https://company.atlassian.net)
            username: Jira username (email)
            api_token: Jira API token
            project_key: Jira project key (e.g., PROJ)
            
        Returns:
            Tuple[bool, str]: (success, message)
        """
        try:
            # Normalize URL
            jira_url = jira_url.rstrip("/")
            
            # Validate URL format
            if not jira_url.startswith("http"):
                jira_url = f"https://{jira_url}"
            
            # Step 1: Test authentication with /myself endpoint
            auth = (username, api_token)
            headers = {
                "Content-Type": "application/json"
            }
            
            myself_url = f"{jira_url}/rest/api/2/myself"
            
            response = requests.get(
                myself_url,
                auth=auth,
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 401:
                return False, "❌ Authentication failed - check username/token"
            elif response.status_code == 404:
                return False, "❌ Jira instance not found - check URL"
            elif response.status_code != 200:
                return False, f"❌ API Error: {response.status_code}"
            
            user_data = response.json()
            display_name = user_data.get("displayName", user_data.get("name", "Unknown User"))
            
            # Step 2: Verify project exists if provided
            if project_key:
                project_url = f"{jira_url}/rest/api/2/project/{project_key}"
                
                project_response = requests.get(
                    project_url,
                    auth=auth,
                    headers=headers,
                    timeout=10
                )
                
                if project_response.status_code == 404:
                    return False, f"❌ Project '{project_key}' not found"
                elif project_response.status_code != 200:
                    return False, f"❌ Project check failed: {project_response.status_code}"
                
                project_data = project_response.json()
                project_name = project_data.get("name", project_key)
                return True, f"✅ Connected as {display_name} to project '{project_name}'"
            else:
                return True, f"✅ Credentials valid! Logged in as {display_name}"
            
        except requests.exceptions.Timeout:
            return False, "❌ Request timeout - check your network"
        except requests.exceptions.ConnectionError:
            return False, "❌ Connection error - check URL and network"
        except json.JSONDecodeError:
            return False, "❌ Invalid response from server"
        except Exception as e:
            return False, f"❌ Validation error: {str(e)}"


def validate_ms_graph(tenant_id: str, client_id: str, client_secret: str, team_id: str) -> Tuple[bool, str]:
    """Wrapper function for MS Graph validation."""
    return MSGraphValidator.validate_credentials(tenant_id, client_id, client_secret, team_id)


def validate_jira(jira_url: str, username: str, api_token: str, project_key: str) -> Tuple[bool, str]:
    """Wrapper function for Jira validation."""
    return JiraValidator.validate_credentials(jira_url, username, api_token, project_key)
