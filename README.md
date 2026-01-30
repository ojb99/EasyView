# EasyView - Team Load Dashboard

A professional Streamlit dashboard that visualizes team capacity by comparing available employees (from Microsoft Graph/Shifts) against open Jira issues. Provides an hourly view of team capacity vs. incoming ticket volume.

## 🎯 Features

- **Hourly Load Visualization**: Overlaid bar chart (Jira tickets) + line chart (available staff)
- **Bottleneck Detection**: Red bars indicate hours where tickets > staff (load_factor > 1)
- **Credential Management**: Secure setup for Jira and Microsoft Graph API integration
- **Detailed Metrics**: Load factor, bottleneck hours, staff availability trends
- **SQLite Backend**: Local event storage with safe async operations
- **FastAPI Webhooks**: Receive real-time Jira webhook updates

## 📋 Project Structure

```
HourView/
├── dashboard.py              # Main Streamlit app (hourly visualization)
├── pages/
│   └── 01_Credential_Setup.py   # Jira + MS Graph credential configuration
├── backend/
│   ├── main.py              # FastAPI service with /webhook & /aggregates endpoints
│   └── __init__.py
├── core/
│   ├── database.py          # SQLite connection & logging functions
│   ├── aggregations.py      # Hourly aggregation with CTE/Pandas gap filling
│   ├── jira_client.py       # Jira API client
│   ├── graph_client.py      # Microsoft Graph API client
│   └── __init__.py
├── data/
│   └── easyview.db          # SQLite database (auto-created)
├── requirements.txt
└── README.md
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Start the FastAPI Backend

Open a terminal and run:

```bash
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```

The API will be available at: http://127.0.0.1:8000

### 3. Start the Streamlit Dashboard

Open another terminal and run:

```bash
streamlit run dashboard.py
```

The dashboard will open at: http://localhost:8501

### 4. Configure Credentials

1. Navigate to the **Credential Setup** page in Streamlit
2. Enter your Jira domain and API token
3. Click "Validate Jira" to test the connection
4. Enter your Microsoft Graph access token
5. Click "Validate Graph" to test the connection

## 🔑 Getting Credentials

### Jira API Token

1. Go to https://id.atlassian.com/manage-profile/security/api-tokens
2. Click "Create API token"
3. Name it "EasyView"
4. Copy the token and paste in the setup page

### Microsoft Graph Access Token

**Quick Method (Development):**
1. Visit https://developer.microsoft.com/graph/graph-explorer
2. Sign in with your Microsoft account
3. Copy the access token from the "Access token" tab

**Production Method:**
```bash
az account get-access-token --resource https://graph.microsoft.com
```

## 📊 Key Components

### 1. Hourly Aggregation (`core/aggregations.py`)

```python
def get_hourly_data(start_date: str, end_date: str) -> List[Dict]:
    """
    Returns hourly data with:
    - available_staff: Count from MS Graph
    - new_jira_tickets: Count from Jira webhooks
    - load_factor: tickets / staff (bottleneck indicator)
    
    Ensures every hour in range is represented (gap filling with Pandas)
    """
```

### 2. FastAPI Endpoints (`backend/main.py`)

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/health` | GET | Health check |
| `/webhook/jira` | POST | Receive Jira webhook events |
| `/aggregates/hourly` | GET | Query hourly data (start_date, end_date) |
| `/aggregates/hourly-today` | GET | Quick access to today's data |
| `/ingest/staff-availability` | POST | Log staff availability |
| `/validate/jira` | POST | Test Jira credentials |
| `/validate/graph` | POST | Test Graph credentials |

### 3. Dashboard Visualization

- **Green line**: Available staff (right y-axis)
- **Blue bars**: Normal ticket load
- **Red bars**: Bottleneck hours (load_factor > 1)
- **Metrics**: Average staff, total tickets, max load factor, bottleneck hours

## 🛠️ Development

### Database Schema

**staff_availability**
```sql
CREATE TABLE staff_availability (
    id INTEGER PRIMARY KEY,
    timestamp DATETIME,
    hour INTEGER,
    date TEXT,
    available_staff INTEGER,
    created_at DATETIME
);
```

**jira_tickets**
```sql
CREATE TABLE jira_tickets (
    id INTEGER PRIMARY KEY,
    issue_key TEXT UNIQUE,
    timestamp DATETIME,
    hour INTEGER,
    date TEXT,
    status TEXT,
    created_at DATETIME
);
```

### Adding Jira Webhooks

Configure your Jira workspace to send webhooks to:
```
http://<your-domain>/webhook/jira
```

**Events to subscribe:**
- Issue Created
- Issue Updated
- Issue Deleted

## 📝 Notes

- Database file is auto-created at `data/easyview.db`
- Credentials are stored in SQLite (should be encrypted in production)
- Dashboard caches data for 5 minutes (`@st.cache_data(ttl=300)`)
- All timestamps are in local timezone

## 🔒 Security Considerations

For **production deployment**:
1. Encrypt credentials in database
2. Use environment variables for sensitive data
3. Implement proper OAuth 2.0 for MS Graph
4. Use HTTPS for all API endpoints
5. Add authentication to FastAPI endpoints

## 📌 Roadmap

- [ ] Team assignment visualization
- [ ] Predictive capacity forecasting
- [ ] Shift scheduling integration
- [ ] Slack notifications for bottlenecks
- [ ] Custom date range alerts
- [ ] Export reports to PDF

---

**Built with ❤️ using Streamlit + FastAPI**
