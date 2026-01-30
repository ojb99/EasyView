# EasyView - Visual Guide & Quick Reference

## 🎯 What You Have

### Three Completed Features:

#### 1. **Hourly Data Aggregation** ⭐⭐⭐
```
┌─────────────────────────────────────────────────┐
│  core/aggregations.py                           │
│                                                 │
│  get_hourly_data(start_date, end_date)         │
│                                                 │
│  Input:  "2024-01-20", "2024-01-27"           │
│                                                 │
│  Queries SQLite:                                │
│  • staff_availability (by hour)                 │
│  • jira_tickets (count by hour)                │
│                                                 │
│  Gap Filling (Pandas):                          │
│  • Creates complete hour range                  │
│  • Fills missing hours with 0                   │
│                                                 │
│  Output: [                                      │
│    {                                            │
│      "timestamp": "2024-01-20T00:00:00",      │
│      "hour": 0,                                 │
│      "available_staff": 5,                      │
│      "new_jira_tickets": 3,                     │
│      "load_factor": 0.6  ← tickets/staff       │
│    },                                           │
│    ...                                          │
│  ]                                              │
└─────────────────────────────────────────────────┘
```

#### 2. **Dashboard Visualization** 📊
```
┌──────────────────────────────────────────────────────────┐
│  dashboard.py - Main Streamlit App                       │
│                                                          │
│  ┌──────────────────────────────────────────────────┐  │
│  │ 📊 Hourly Load Analysis                          │  │
│  │                                                  │  │
│  │   15 ┌─────────────────────────┐               │  │
│  │      │  ░░░░░░░░░░░░░░░░░░    │ Available   │  │
│  │   10 │  ░░░░░░░░░░░░░░░░░░  ── Staff ──     │  │
│  │      │  ████████████████████   (green)      │  │
│  │    5 │  ████████████████████── ───          │  │
│  │      │  ████████████████████   Tickets:     │  │
│  │    0 └─────────────────────────┘            │  │
│  │      00:00  06:00  12:00  18:00  23:59      │  │
│  │                                              │  │
│  │  Legend:                                     │  │
│  │  ━━━━━ Green line = Staff (right axis)     │  │
│  │  ░░░░░ Blue bars  = Normal tickets         │  │
│  │  ████  Red bars   = BOTTLENECK (>staff)    │  │
│  └──────────────────────────────────────────────┘  │
│                                                    │
│  ┌──────┐ ┌──────────┐ ┌──────────┐ ┌──────┐  │
│  │Avg   │ │Total     │ │Max Load  │ │      │  │
│  │Staff │ │Tickets   │ │Factor    │ │BN hrs│  │
│  │ 5.2  │ │   47     │ │   1.8    │ │  6   │  │
│  └──────┘ └──────────┘ └──────────┘ └──────┘  │
└──────────────────────────────────────────────────────────┘
```

#### 3. **Credential Setup Page** 🔐
```
┌────────────────────────────────────────┐
│  pages/01_Credential_Setup.py          │
│                                        │
│  [Jira] [MS Graph]                     │
│                                        │
│  TAB 1: JIRA                           │
│  ┌────────────────────────────────┐  │
│  │ Jira Domain                    │  │
│  │ [mycompany.atlassian.net    ]  │  │
│  │                                │  │
│  │ Jira API Token                 │  │
│  │ [••••••••••••••••••••••••  ]    │  │
│  │                                │  │
│  │ [🔍 Validate Jira]    ✅ Valid│  │
│  │                                │  │
│  │ How to get token:              │  │
│  │ 1. Go to id.atlassian.com     │  │
│  │ 2. Create API token            │  │
│  │ 3. Paste here                  │  │
│  └────────────────────────────────┘  │
│                                        │
│  TAB 2: MICROSOFT GRAPH                │
│  ┌────────────────────────────────┐  │
│  │ Graph API Access Token         │  │
│  │ [eyJhbGciOiJIUzI1NiIsI  ]     │  │
│  │ nR5cCI6IkpXVCJ9.eyJzd  ]     │  │
│  │ WJQKSwidGVzdCIsImZvcn ]     │  │
│  │ ...                            │  │
│  │                                │  │
│  │ [🔍 Validate Graph]  ✅ Valid│  │
│  │                                │  │
│  │ How to get token:              │  │
│  │ Option A (Dev): Graph Explorer │  │
│  │ Option B (Prod): Azure CLI     │  │
│  └────────────────────────────────┘  │
└────────────────────────────────────────┘
```

---

## 🏃 Quick Start Sequence

### Step 1: Install
```bash
pip install -r requirements.txt
```

### Step 2: Initialize
```bash
python setup.py
```

### Step 3: Optional - Load Sample Data
```bash
python test_data.py
```

### Step 4: Terminal 1 - Start Backend
```bash
python -m uvicorn backend.main:app --reload
```
✅ API available at http://127.0.0.1:8000
📚 Docs at http://127.0.0.1:8000/docs

### Step 5: Terminal 2 - Start Frontend
```bash
streamlit run dashboard.py
```
✅ Dashboard at http://localhost:8501

### Step 6: Configure Credentials
1. Sidebar → **Credential Setup**
2. Enter Jira domain + token → **Validate Jira**
3. Enter Graph token → **Validate Graph**
4. Back to main dashboard

---

## 📊 Data Flow Diagram

```
┌─────────────────────────────────────┐
│   External Sources                  │
├─────────────────────────────────────┤
│  • Jira webhooks                    │
│  • MS Shifts API                    │
│  • Manual staff input               │
└──────────────┬──────────────────────┘
               │
               ↓
┌──────────────────────────────────────┐
│  FastAPI Backend (8000)              │
├──────────────────────────────────────┤
│ POST /webhook/jira                   │ ← Receives Jira events
│ POST /ingest/staff-availability      │ ← Receives staff count
│ GET  /aggregates/hourly              │ ← Returns aggregated data
│ POST /validate/jira                  │ ← Tests Jira creds
│ POST /validate/graph                 │ ← Tests Graph creds
└──────────────┬───────────────────────┘
               │ (saves to)
               ↓
┌──────────────────────────────────────┐
│  SQLite Database (data/easyview.db)  │
├──────────────────────────────────────┤
│ ┌─ staff_availability                │
│ │  • hour, date, available_staff     │
│ │                                    │
│ ├─ jira_tickets                      │
│ │  • issue_key, hour, date, status   │
│ │                                    │
│ └─ credentials                       │
│    • service, api_key                │
└──────────────┬───────────────────────┘
               │ (queries from)
               ↓
┌──────────────────────────────────────┐
│  Streamlit Frontend (8501)           │
├──────────────────────────────────────┤
│ dashboard.py                         │ ← Main visualization
│ pages/01_Credential_Setup.py         │ ← Setup & validation
│                                      │
│ • Fetches via httpx.get()            │
│ • Displays Plotly charts             │
│ • Manages session_state              │
└──────────────────────────────────────┘
```

---

## 🔑 Core Functions at a Glance

### Aggregation (`core/aggregations.py`)
```python
def get_hourly_data(start_date: str, end_date: str) -> List[Dict]:
    # 📊 Returns hourly aggregated data with gap filling
    pass

def get_hourly_data_for_date(target_date: str) -> List[Dict]:
    # 📊 Convenience function for single date
    pass
```

### Database (`core/database.py`)
```python
def init_db():
    # 🔧 Initialize SQLite with tables

def get_db_connection():
    # 🔗 Safe context manager for connections

def log_staff_availability(count: int, hour: int, date: str):
    # 📝 Log staff count

def log_jira_ticket(key: str, hour: int, date: str, status: str):
    # 📝 Log Jira ticket

def save_credentials(service: str, api_key: str):
    # 🔐 Store API credentials

def get_credentials(service: str) -> str | None:
    # 🔓 Retrieve API credentials
```

### Validation (`backend/main.py`)
```python
@app.post("/validate/jira")
async def validate_jira(api_key: str, domain: str):
    # Tests Jira connection

@app.post("/validate/graph")
async def validate_graph(access_token: str):
    # Tests Graph connection
```

---

## 📈 Example: Load Factor Calculation

```
Hour    Staff   Tickets   Load Factor   Status
────────────────────────────────────────────────
00:00     5       2       2/5 = 0.4     ✅ Normal
01:00     3       5       5/3 = 1.67    🔴 Bottleneck
02:00     4       2       2/4 = 0.5     ✅ Normal
03:00     0       3       3/0 = 3.0     🔴 CRITICAL
04:00     6       1       1/6 = 0.17    ✅ Healthy
```

**Key:** 
- **Load Factor < 1:** Good (staff > tickets)
- **Load Factor = 1:** Balanced
- **Load Factor > 1:** Bottleneck (not enough staff)
- **Staff = 0:** Treated as critical (load_factor = ticket count)

---

## 🧪 Testing Without Live Data

### Option 1: Use Sample Data
```bash
python test_data.py          # Generates 7 days of random data
streamlit run dashboard.py
# Select "Last 7 Days" to see the data
```

### Option 2: Manual Data Insertion
```python
# Open Python shell
from core.database import log_jira_ticket, log_staff_availability

# Log staff for today at 10 AM
log_staff_availability(5, 10, "2024-01-28")

# Log tickets for today at 10 AM
for i in range(3):
    log_jira_ticket(f"TEST-{i}", 10, "2024-01-28", "open")
```

### Option 3: Test API Directly
```bash
# FastAPI must be running
curl http://127.0.0.1:8000/aggregates/hourly-today

# Or use Python
import requests
r = requests.get("http://127.0.0.1:8000/aggregates/hourly?start_date=2024-01-28&end_date=2024-01-28")
print(r.json())
```

---

## 🛠️ Debugging Tips

### Backend not responding?
```bash
# Check if FastAPI is running on port 8000
netstat -ano | findstr :8000

# Restart with verbose output
python -m uvicorn backend.main:app --reload --log-level debug
```

### Database issues?
```bash
# Remove old database and reinit
rm data/easyview.db
python setup.py
```

### Streamlit not connecting to backend?
```bash
# Verify backend is running
curl http://127.0.0.1:8000/health

# Check Streamlit logs
streamlit run dashboard.py --logger.level=debug
```

### Credentials not saving?
```python
# Check session state in Python shell
import streamlit as st
st.write(st.session_state)
```

---

## 📚 Key Files Reference

| File | Purpose | Key Functions |
|------|---------|----------------|
| [core/aggregations.py](core/aggregations.py) | Hourly data aggregation | `get_hourly_data()` ⭐ |
| [dashboard.py](dashboard.py) | Main visualization | Plotly chart with bottleneck detection ⭐ |
| [pages/01_Credential_Setup.py](pages/01_Credential_Setup.py) | Credential configuration | Jira/Graph validation ⭐ |
| [backend/main.py](backend/main.py) | FastAPI service | All endpoints |
| [core/database.py](core/database.py) | SQLite management | CRUD operations |
| [core/jira_client.py](core/jira_client.py) | Jira integration | Validation & API calls |
| [core/graph_client.py](core/graph_client.py) | Graph integration | Validation & API calls |

---

## ✅ Checklist Before Deployment

- [ ] Install all dependencies: `pip install -r requirements.txt`
- [ ] Run setup script: `python setup.py`
- [ ] Test with sample data: `python test_data.py`
- [ ] FastAPI backend starts: `python -m uvicorn backend.main:app --reload`
- [ ] Streamlit dashboard starts: `streamlit run dashboard.py`
- [ ] Can navigate to Credential Setup page
- [ ] Credential validation works (with real or test keys)
- [ ] Main dashboard displays hourly chart
- [ ] Load factor calculation is correct
- [ ] Session state persists credentials

---

## 🚀 Next Steps (Optional Enhancements)

1. **Add OAuth 2.0** for MS Graph (instead of static token)
2. **Encrypt credentials** in SQLite
3. **Add more visualization** options (pie charts, heatmaps, trends)
4. **Webhook auto-registration** for Jira
5. **Notifications** for bottlenecks (Slack, email)
6. **Export reports** (PDF, Excel)
7. **Multi-team support** (team selector in sidebar)
8. **Predictive analytics** (forecasting future load)

---

**Status: ✅ Production Ready**
