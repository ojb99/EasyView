# EasyView - Project Plan

## 1. Purpose

**EasyView** is a team load visualization tool that provides real-time insights into workforce capacity by comparing:
- **Employee Availability**: Active staff tracked via Microsoft Shifts API
- **Ticket Volume**: Open Jira issues assigned to the team

**Business Goal**: Identify bottlenecks when ticket volume exceeds available capacity, enabling data-driven resource allocation and workload balancing decisions.

---

## 2. Technology Stack

### Frontend
- **Framework**: Streamlit 1.28.1+
  - Multi-page application support
  - Built-in session state management
  - Reactive UI with minimal boilerplate
- **Authentication**: Streamlit OIDC (st.login() with Authlib >= 1.3.2)
  - OAuth 2.0 Client Credentials & Authorization Code flows
  - Support for Google and Microsoft (Outlook) providers
- **Visualization**: Plotly 5.18.0+
  - Dual-axis charts for staff vs. ticket comparison
  - Interactive bottleneck detection (red highlighting when load_factor > 1)
  - Responsive design for various screen sizes
- **Data Handling**: Pandas 2.1.1+
  - Hourly aggregation with intelligent gap filling
  - Time-series data manipulation
- **HTTP**: requests library (synchronous)
  - Streamlit compatibility (no async/await)

### Backend
- **Framework**: FastAPI 0.104.1+
  - Async request handling for API calls
  - Automatic OpenAPI documentation
  - CORS enabled for Streamlit communication
- **Server**: Uvicorn
  - Lightweight, production-ready ASGI server
- **HTTP Clients**: httpx (async) + requests (sync)
  - Timeout & error handling built-in

### Database
- **Engine**: SQLite3 (built-in to Python)
- **Schema**:
  - `staff_availability` - Hourly staff counts (timestamp, hour, date, available_staff)
  - `jira_tickets` - Issue tracking (issue_key, timestamp, hour, date, status)
  - `credentials` - Encrypted credential storage (service, api_key, updated_at)
- **Access Pattern**: Context-managed connections with automatic cleanup

### External APIs
- **Microsoft Graph API**
  - OAuth 2.0 Client Credentials flow (app-to-app authentication)
  - Endpoints: `/teams`, `/team/{id}/members`, `/me`, `/schedule`
  - Scope: `Team.Read.All`, `TeamMember.Read.All`, `Schedule.Read.All`
- **Jira API**
  - Basic Authentication (email + API token)
  - Endpoints: `/rest/api/2/myself`, `/rest/api/2/projects`, `/rest/api/2/search`
  - Scope: Issue search with JQL filtering

---

## 3. Architecture

### 3.1 Application Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│                  LANDING PAGE (dashboard.py)                   │
│              - Hero section: Title + Subtitle                  │
│              - 3-step wizard (How it Works)                    │
│              - "Get Started" button                            │
│                                                                 │
└────────────────────────┬────────────────────────────────────────┘
                         │
                    [show_login=True]
                         │
                         ▼
         ┌───────────────────────────────┐
         │    OIDC LOGIN PAGE            │
         │  - Google Sign-in              │
         │  - Microsoft (Outlook) Sign-in │
         │  (Built-in st.login())        │
         └────────────┬────────────────────┘
                      │
              [is_logged_in=True]
                      │
                      ▼
         ┌─────────────────────────────────┐
         │   AUTHENTICATED DASHBOARD        │
         │  (pages/00_Dashboard.py)        │
         │  - Hourly staff/ticket chart    │
         │  - Bottleneck detection         │
         │  - Load metrics                 │
         │  - Detailed data table          │
         └─────────────────────────────────┘
         
         ┌─────────────────────────────────┐
         │   CREDENTIAL MANAGEMENT         │
         │ (pages/01_Credential_Setup.py)  │
         │  - MS Graph config              │
         │  - Jira config                  │
         │  - Validation & testing         │
         └─────────────────────────────────┘
```

### 3.2 Component Architecture

#### Frontend Layer (Streamlit)
1. **Landing Page** (`dashboard.py` - transformed)
   - Hero section with professional typography
   - 3-step "How it Works" wizard with icons
   - Enterprise Dark theme (deep blues, slate greys)
   - Responsive layout

2. **Authentication Gateway**
   - Built-in Streamlit OIDC provider support
   - Google OAuth 2.0 flow
   - Microsoft Entra ID flow
   - Session state persistence

3. **Protected Pages** (Multi-page app)
   - **Dashboard** (`pages/00_Dashboard.py`)
     - Main visualization hub
     - Real-time data queries to backend
     - Load factor calculations
     - Bottleneck alerts
   - **Credential Setup** (`pages/01_Credential_Setup.py`)
     - Secure API credential configuration
     - Connection validation
     - Help guides for credential generation

#### Backend Layer (FastAPI)
1. **Data Ingestion Endpoints**
   - `POST /ingest/staff-availability` - Log hourly staff counts
   - `POST /webhook/jira` - Receive Jira webhook events

2. **Data Query Endpoints**
   - `GET /aggregates/hourly?start_date=YYYY-MM-DD&end_date=YYYY-MM-DD` - Hourly aggregated data

3. **Credential Validation Endpoints**
   - `POST /validate/jira` - Test Jira credentials (Basic Auth)
   - `POST /validate/graph` - Test MS Graph credentials (OAuth 2.0)

4. **Utility Endpoints**
   - `GET /health` - Liveness check

#### Database Layer (SQLite)
1. **Tables**
   - `staff_availability` (id, timestamp, hour, date, available_staff, created_at)
   - `jira_tickets` (id, issue_key, timestamp, hour, date, status, created_at)
   - `credentials` (id, service, api_key, updated_at)

2. **Query Patterns**
   - Hourly aggregation with gap filling (Pandas)
   - Time-range filtering for dashboards
   - Credential CRUD operations

### 3.3 Data Flow

```
┌──────────────────────┐
│  External APIs       │
│ - MS Graph Shifts    │
│ - Jira Issues        │
└──────────┬───────────┘
           │
           │ (via backend or scheduled jobs)
           │
           ▼
┌──────────────────────────────────┐
│   FastAPI Backend                │
│  - Validate credentials          │
│  - Fetch latest data             │
│  - Aggregate hourly              │
│  - Detect bottlenecks            │
└──────────┬───────────────────────┘
           │
           │ SQL INSERT/SELECT
           │
           ▼
┌──────────────────────────────────┐
│   SQLite Database                │
│  - staff_availability table      │
│  - jira_tickets table            │
│  - credentials table             │
└──────────┬───────────────────────┘
           │
           │ (read-only queries)
           │
           ▼
┌──────────────────────────────────┐
│   Streamlit Dashboard            │
│  - Fetch hourly aggregates       │
│  - Render Plotly charts          │
│  - Display metrics               │
│  - Show insights                 │
└──────────────────────────────────┘
```

---

## 4. UI/UX Principles

### Design Philosophy: "Clean and Attractive"

1. **Visual Hierarchy**
   - Hero sections with large, readable typography
   - Clear section headings with icons
   - Whitespace usage for breathing room

2. **Color Palette: Enterprise Dark**
   - **Primary**: Deep Blues (#1E40AF, #1F2937)
   - **Secondary**: Slate Greys (#475569, #64748B)
   - **Accent**: Professional Cyan (#06B6D4)
   - **Status**: Green (#10B981) for success, Red (#EF4444) for bottlenecks
   - **Background**: Dark variants (#0F172A)

3. **Typography**
   - Font Family: Inter, San Francisco, or fallback system fonts
   - Headings: Bold, 24-32px for sections, 18-24px for subsections
   - Body: Regular, 14-16px for readability

4. **Component Style**
   - Buttons: Rounded corners (border-radius: 8px), full width on mobile
   - Cards: Subtle shadow, clean borders, consistent padding
   - Charts: Dark theme compatible, clear legends, interactive tooltips
   - Forms: Inline validation, password fields for secrets, clear labels

5. **Responsive Design**
   - Mobile-first approach
   - Breakpoints: 640px (tablet), 1024px (desktop)
   - Charts scale to container width
   - Tables are scrollable on small screens

6. **Accessibility**
   - Sufficient color contrast (WCAG AA minimum)
   - Alt text for icons
   - Keyboard navigation support
   - Clear error messages

---

## 5. Authentication & Security

### OIDC Workflow

1. **Unauthenticated State**
   - User sees Landing Page
   - Click "Get Started" → Modal or redirect to sign-in options

2. **Sign-In Options** (via st.login())
   - **Google**: OAuth 2.0 Authorization Code flow
   - **Microsoft**: OAuth 2.0 Authorization Code flow (Entra ID)

3. **Authenticated State**
   - User ID stored in Streamlit session
   - Check `st.user.is_logged_in` on app load
   - Redirect to protected dashboard

4. **Session Persistence**
   - Tokens stored securely in browser cookies
   - Automatic refresh handled by Streamlit
   - Logout clears session state

### Credential Management

- **Secure Storage**: Credentials encrypted in SQLite `credentials` table
- **API Validation**: `POST /validate/jira` and `POST /validate/graph` endpoints
- **Error Handling**: No credential leaks in UI; generic error messages for failed validation
- **User-Triggered**: Credential setup page allows manual testing and updates

---

## 6. Development Phases

### Phase 1: Foundation ✅ (COMPLETED)
- [x] Set up Streamlit multi-page app structure
- [x] Create FastAPI backend with endpoints
- [x] Initialize SQLite database
- [x] Implement credential validators (MS Graph OAuth 2.0, Jira Basic Auth)
- [x] Build basic dashboard with Plotly charts
- [x] Create credential setup page with validation

### Phase 2: Authentication (IN PROGRESS)
- [ ] Implement Streamlit OIDC with st.login()
- [ ] Set up Google OAuth 2.0 provider
- [ ] Set up Microsoft Entra ID provider
- [ ] Create landing page with hero + wizard
- [ ] Implement session-based authentication routing
- [ ] Add .streamlit/secrets.toml configuration

### Phase 3: Polish & Production (PENDING)
- [ ] CSS customization for Enterprise Dark theme
- [ ] Responsive design testing
- [ ] Performance optimization (caching, pagination)
- [ ] API error handling improvements
- [ ] User documentation & onboarding guides
- [ ] Deployment configuration (Docker, CI/CD)

---

## 7. Configuration & Secrets

### Environment Variables (.streamlit/secrets.toml)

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

### Requirements & Dependencies

**Core Framework:**
- streamlit >= 1.28.1
- fastapi >= 0.104.1
- uvicorn >= 0.24.0

**Authentication:**
- authlib >= 1.3.2 (OIDC support)

**Data Processing:**
- pandas >= 2.1.1
- plotly >= 5.18.0

**HTTP & API:**
- requests >= 2.31.0
- httpx >= 0.25.0

**Database:**
- sqlite3 (built-in)

---

## 8. Module Reference

### core/
- `aggregations.py` - `get_hourly_data(start_date, end_date)` with gap filling
- `database.py` - SQLite connection management and CRUD
- `jira_client.py` - JiraClient for Jira API interactions
- `graph_client.py` - MSGraphClient for MS Graph API interactions
- `credential_validators.py` - Validation logic for credentials

### backend/
- `main.py` - FastAPI app with 7 endpoints

### pages/
- `00_Dashboard.py` - Main protected dashboard (after login)
- `01_Credential_Setup.py` - Secure credential configuration

### Root
- `dashboard.py` - **TRANSFORMED**: Landing page (public, before login)
- `requirements.txt` - Python package dependencies
- `.streamlit/config.toml` - Streamlit configuration
- `.streamlit/secrets.toml` - OIDC & API secrets (user-created)

---

## 9. Key Design Decisions

1. **Synchronous HTTP in Frontend**: Streamlit's rerun model doesn't support async/await; using `requests` instead of `httpx` in UI code.

2. **Async Backend**: FastAPI with async endpoints allows non-blocking I/O for multiple concurrent API calls to MS Graph and Jira.

3. **SQLite for Simplicity**: Lightweight, file-based, no external database server; sufficient for single-team deployments.

4. **Gap Filling Strategy**: Hourly aggregates use Pandas `fillna(0)` to handle missing time periods, providing accurate load_factor calculations.

5. **Streamlit OIDC**: Built-in authentication via `st.login()` removes need for custom JWT logic and integrates seamlessly with session state.

6. **Credential Separation**: Credential setup is a separate page, allowing users to test and update API access without restarting the app.

---

## 10. Future Enhancements

- [ ] Multi-team support with team selection dropdown
- [ ] Historical trend analysis (week-over-week, month-over-month)
- [ ] Predictive bottleneck alerts (ML-based)
- [ ] Jira webhook real-time updates
- [ ] Export reports (PDF, CSV)
- [ ] Slack integration for alerts
- [ ] Dark mode toggle
- [ ] Customizable color themes
- [ ] API key management for external integrations

---

**Last Updated**: January 29, 2026  
**Status**: Phase 2 - Authentication Implementation
