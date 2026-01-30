# EasyView - OIDC Authentication Setup Guide

## Overview

EasyView now includes built-in OIDC (OpenID Connect) authentication support with Google and Microsoft (Outlook) providers using Streamlit's native authentication features.

## Quick Start

### 1. Copy the Secrets Template

```bash
cp .streamlit/secrets.toml.template .streamlit/secrets.toml
```

### 2. Configure Your Secrets

Edit `.streamlit/secrets.toml` and fill in your credentials:

```toml
# Google OAuth 2.0
[google]
client_id = "YOUR_GOOGLE_CLIENT_ID.apps.googleusercontent.com"
client_secret = "YOUR_GOOGLE_CLIENT_SECRET"

# Microsoft Entra ID (Outlook)
[microsoft]
client_id = "YOUR_MICROSOFT_CLIENT_ID"
client_secret = "YOUR_MICROSOFT_CLIENT_SECRET"
server_metadata_url = "https://login.microsoftonline.com/common/v2.0/.well-known/openid-configuration"

# Backend API
[backend]
base_url = "http://127.0.0.1:8000"

# Database
[database]
path = "./data/hourview.db"
```

### 3. Run the Application

```bash
# Using the new app.py entry point with authentication
streamlit run app.py

# Or run the traditional dashboard (without auth)
streamlit run dashboard.py
```

---

## Setting Up OIDC Providers

### Google OAuth 2.0

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Create a new project or select an existing one
3. Enable the "Google+ API"
4. Create OAuth 2.0 credentials:
   - Application type: Web application
   - Authorized redirect URIs:
     - `http://localhost:8501/` (development)
     - `http://localhost:8501/auth/callback` (alternate)
     - Your production domain (e.g., `https://easyview.company.com`)
5. Copy the **Client ID** and **Client Secret** to `.streamlit/secrets.toml`

### Microsoft Entra ID (Outlook)

1. Go to [Azure Portal](https://portal.azure.com)
2. Navigate to **Azure Active Directory** → **App registrations**
3. Click **New registration**
   - Name: "EasyView"
   - Supported account types: "Accounts in this organizational directory only"
4. Under **Certificates & secrets**, create a new Client Secret
5. Under **Authentication**, add Redirect URIs:
   - `http://localhost:8501/` (development)
   - `http://localhost:8501/auth/callback` (alternate)
   - Your production domain (e.g., `https://easyview.company.com`)
6. Copy the **Application (client) ID**, **Client Secret**, and Tenant ID
7. Set the following in `.streamlit/secrets.toml`:
   ```toml
   [microsoft]
   client_id = "APPLICATION_ID"
   client_secret = "CLIENT_SECRET"
   server_metadata_url = "https://login.microsoftonline.com/TENANT_ID/v2.0/.well-known/openid-configuration"
   ```

---

## Application Flow

### Without Authentication (dashboard.py)
- User sees the landing page directly
- No authentication required
- Simple, quick access for testing

### With Authentication (app.py)
1. **Landing Page** - Public page with hero section and 3-step wizard
2. **"Get Started" Button** - Shows sign-in options
3. **OAuth Sign-In** - User selects Google or Microsoft
4. **Protected Dashboard** - Access to full application features
5. **Credential Setup** - Configure MS Graph and Jira APIs
6. **Sidebar Navigation** - Access to different pages (Dashboard, Credentials, Settings)
7. **Logout** - Return to landing page

---

## Session State Variables

The application manages the following session state:

```python
# Authentication
st.session_state.is_authenticated      # Boolean: user logged in?
st.session_state.user_info             # Dict: name, email, provider
st.session_state.auth_provider         # String: 'google' or 'microsoft'

# Navigation
st.session_state.show_login            # Boolean: show sign-in options
st.session_state.current_page          # String: 'landing', 'dashboard', 'credentials', 'settings'

# Credentials
st.session_state.jira_validated        # Boolean: Jira connection validated?
st.session_state.msgraph_validated     # Boolean: MS Graph connection validated?
```

---

## Running in Production

### Using Gunicorn + Streamlit

```bash
# Install production server
pip install gunicorn

# Run with Gunicorn (production)
gunicorn --workers=4 --worker-class=sync -b 0.0.0.0:8000 app:_get_streamlit_script_run_ctx
```

### Docker Deployment

Create a `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

# Expose port
EXPOSE 8501

# Run Streamlit
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

Build and run:

```bash
docker build -t easyview .
docker run -p 8501:8501 -v $(pwd)/.streamlit:/app/.streamlit easyview
```

---

## Security Best Practices

1. **Secrets Management**
   - Never commit `.streamlit/secrets.toml` to Git
   - Add it to `.gitignore`
   - Use environment variables in production

2. **HTTPS in Production**
   - Always use HTTPS for OAuth redirects
   - Use a reverse proxy (nginx, Traefik) with SSL certificates

3. **Token Storage**
   - Tokens are stored in secure browser cookies
   - Never exposed in URL parameters
   - Automatically refreshed by Streamlit

4. **Credential Validation**
   - All API credentials validated before storage
   - No plaintext credentials in database
   - Password fields used for secrets

5. **Access Control**
   - Protected pages only accessible when `is_authenticated=True`
   - Automatic logout on tab close or timeout
   - Session data cleared on logout

---

## Troubleshooting

### Secrets File Not Found

```
FileNotFoundError: .streamlit/secrets.toml not found
```

**Solution:** Create the file from the template:
```bash
cp .streamlit/secrets.toml.template .streamlit/secrets.toml
```

### Redirect URI Mismatch

```
Error: redirect_uri_mismatch - The redirect URI in the request does not match
```

**Solution:** 
1. Check your OAuth provider settings
2. Ensure redirect URI exactly matches (including trailing slash)
3. Common URLs:
   - `http://localhost:8501/`
   - `http://localhost:8501/auth/callback`

### Token Expired

**Solution:** Tokens are automatically refreshed. If issues persist, log out and log back in.

### Credentials Won't Validate

1. Check `.streamlit/secrets.toml` has correct values
2. Restart Streamlit: `Ctrl+C` then `streamlit run app.py`
3. Check backend is running: `http://127.0.0.1:8000/health`

---

## Next Steps

1. ✅ Create `.streamlit/secrets.toml` with your OAuth credentials
2. ✅ Run `streamlit run app.py` to test authentication
3. ✅ Go to **Credential Setup** page to configure MS Graph and Jira
4. ✅ View real-time team capacity on the **Dashboard**

---

## References

- [Streamlit Authentication Docs](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-authentication)
- [Authlib Documentation](https://docs.authlib.org/)
- [Google OAuth 2.0](https://developers.google.com/identity/protocols/oauth2)
- [Microsoft Identity Platform](https://learn.microsoft.com/en-us/azure/active-directory/develop/)
- [OpenID Connect](https://openid.net/connect/)

---

**Last Updated:** January 29, 2026  
**Version:** 2.0 (OIDC Authentication)
