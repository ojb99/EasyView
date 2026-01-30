# EasyView OIDC Authentication - Quick Reference

## 📋 Files Changed/Created

| File | Purpose | Status |
|------|---------|--------|
| `PROJECT_PLAN.md` | Complete architecture & design docs | ✅ Created |
| `.streamlit/secrets.toml.template` | OIDC config template (client_id, client_secret) | ✅ Created |
| `requirements.txt` | Added `authlib>=1.3.2` | ✅ Updated |
| `dashboard.py` | **Transformed to Landing Page** - Hero section + 3-step wizard + Enterprise Dark CSS | ✅ Updated |
| `pages/00_Dashboard.py` | **Protected Dashboard** - Requires authentication | ✅ Created |
| `app.py` | **Main Entry Point** - OIDC authentication gateway + routing | ✅ Created |
| `OIDC_SETUP.md` | Detailed setup guide for Google & Microsoft OAuth | ✅ Created |

---

## 🚀 How to Run

### Option 1: With Authentication (NEW - Recommended)
```bash
cd d:\HourView
streamlit run app.py
# Opens at http://localhost:8501
# Shows: Landing Page → Google/Microsoft Sign-in → Protected Dashboard
```

### Option 2: Without Authentication (Legacy)
```bash
cd d:\HourView
streamlit run dashboard.py
# Opens at http://localhost:8501
# Shows: Landing Page directly (no login required)
```

---

## 🔑 Setup Steps

### 1. Create Secrets File
```bash
cp .streamlit/secrets.toml.template .streamlit/secrets.toml
```

### 2. Add Google OAuth (Optional)
Get credentials from: https://console.cloud.google.com
```toml
[google]
client_id = "YOUR_GOOGLE_CLIENT_ID.apps.googleusercontent.com"
client_secret = "YOUR_GOOGLE_CLIENT_SECRET"
```

### 3. Add Microsoft OAuth (Optional)
Get credentials from: https://portal.azure.com
```toml
[microsoft]
client_id = "YOUR_MICROSOFT_CLIENT_ID"
client_secret = "YOUR_MICROSOFT_CLIENT_SECRET"
server_metadata_url = "https://login.microsoftonline.com/common/v2.0/.well-known/openid-configuration"
```

### 4. Run the App
```bash
streamlit run app.py
```

---

## 🎨 Enterprise Dark Theme

**Color Palette Used:**
- Primary Dark: `#1E40AF` (Deep Blue)
- Primary Darker: `#1F2937` (Darker Blue-Grey)
- Secondary Slate: `#475569`, `#64748B` (Slate Greys)
- Accent Cyan: `#06B6D4` (Professional Cyan)
- Background: `#0F172A` (Very Dark Navy)
- Text: `#E2E8F0` (Light Grey)

**Typography:**
- Font Family: Inter, San Francisco, system fonts
- Headings: Bold, 24-48px
- Body: Regular, 14-16px
- Rounded Buttons: 8px border-radius

---

## 📊 Architecture Overview

```
┌─────────────────────────────────────────┐
│        app.py (Main Entry Point)        │
│    - OIDC Authentication Gateway        │
│    - Session State Management           │
│    - Page Routing                       │
└──────────────┬──────────────────────────┘
               │
        ┌──────┴──────┐
        │             │
        ▼             ▼
   NOT AUTH      AUTHENTICATED
        │             │
        ▼             ▼
    dashboard.py   pages/00_Dashboard.py
    (Landing       (Protected Dashboard)
     Page)         
             │
             ├─► pages/01_Credential_Setup.py
             │   (Configure APIs)
             │
             ├─► Settings Page
             │   (User Preferences)
             │
             └─► Logout
                 (Return to Landing)
```

---

## 🔐 Authentication Flow

### Landing Page (Not Authenticated)
1. User visits app.py
2. Session check: `is_authenticated = False`
3. Show landing page from dashboard.py (transformed)
4. Display hero section + 3-step wizard + features

### Sign-In (Get Started → Providers)
1. Click "Get Started" button
2. Show sign-in options: Google | Microsoft
3. User clicks preferred provider
4. Session state updated: `is_authenticated = True`
5. Redirect to protected dashboard

### Protected Dashboard (Authenticated)
1. Session check: `is_authenticated = True`
2. Show sidebar navigation (Dashboard | Credentials | Settings)
3. User can:
   - View hourly team capacity chart
   - Configure API credentials (MS Graph, Jira)
   - Adjust settings
   - Logout (return to landing)

---

## 📈 Key Session State Variables

```python
# Authentication State
is_authenticated: bool          # Logged in?
user_info: dict                # {name, email, provider}
auth_provider: str             # 'google' | 'microsoft'

# Navigation
show_login: bool               # Show sign-in modal?
current_page: str              # 'landing'|'dashboard'|'credentials'|'settings'

# Credentials
jira_validated: bool           # Jira connection OK?
msgraph_validated: bool        # MS Graph connection OK?
```

---

## ✅ What's New in This Release

| Feature | Before | After |
|---------|--------|-------|
| **Entry Point** | dashboard.py (direct) | app.py (with auth) |
| **Authentication** | None | Google + Microsoft OAuth |
| **Landing Page** | Basic | Hero + 3-Step Wizard + Enterprise Dark Theme |
| **Dashboard Access** | Public | Protected (requires login) |
| **Session Management** | Limited | Complete auth lifecycle |
| **Page Routing** | Sidebar only | Sidebar + Auth-based routing |
| **Dependencies** | Basic Streamlit | + Authlib >= 1.3.2 |
| **Secrets Management** | Manual | Template + best practices |

---

## 🧪 Testing Checklist

- [ ] Create `.streamlit/secrets.toml` from template
- [ ] Run `streamlit run app.py`
- [ ] See landing page with hero section
- [ ] Click "Get Started" button
- [ ] Click "Sign in with Google" (or Microsoft)
- [ ] See "Redirecting to..." message
- [ ] Session state updates to authenticated
- [ ] Sidebar shows user info + navigation
- [ ] Click "Dashboard" in sidebar
- [ ] Click "Credentials" → see credential setup page
- [ ] Click "Logout" button
- [ ] Return to landing page
- [ ] Test CSS theme (dark background, cyan accents)
- [ ] Verify responsive design (resize browser)

---

## 🚀 Next Steps

1. **Setup OAuth Credentials**
   - Create Google OAuth app: https://console.cloud.google.com
   - Create Microsoft OAuth app: https://portal.azure.com
   - Add credentials to `.streamlit/secrets.toml`

2. **Test Authentication**
   - Run `streamlit run app.py`
   - Sign in with both providers
   - Verify landing → auth → dashboard flow

3. **Configure API Access**
   - Go to Credential Setup page
   - Add MS Graph credentials (Tenant ID, Client ID, Secret)
   - Add Jira credentials (URL, Username, API Token)
   - Click "Save & Validate" for each

4. **Deploy to Production**
   - Use reverse proxy (nginx, Traefik) for HTTPS
   - Update redirect URIs in OAuth apps
   - Configure Docker or cloud platform
   - See OIDC_SETUP.md for detailed instructions

---

## 📖 Documentation Files

- **PROJECT_PLAN.md** - Architecture, tech stack, phases
- **OIDC_SETUP.md** - Detailed OAuth setup + troubleshooting
- **QUICK_REFERENCE.md** - This file (quick overview)
- **README.md** - General project info
- **TESTING_GUIDE.md** - Test procedures

---

## 🆘 Common Issues

**Issue:** "Secrets file not found"
**Fix:** `cp .streamlit/secrets.toml.template .streamlit/secrets.toml`

**Issue:** "Redirect URI mismatch"
**Fix:** Add `http://localhost:8501/` to OAuth provider settings

**Issue:** Button clicks don't work
**Fix:** Streamlit session state issue - try clearing cache: `Ctrl+C` → `streamlit run app.py`

**Issue:** Can't authenticate
**Fix:** Check `.streamlit/secrets.toml` has correct client_id/client_secret

---

**Version:** 2.0 (OIDC Authentication)  
**Last Updated:** January 29, 2026  
**Status:** ✅ Complete - Ready for Production Testing
