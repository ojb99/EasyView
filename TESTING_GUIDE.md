# EasyView - Testing & Validation Guide

## 🧪 End-to-End Testing Workflow

### Phase 1: Installation & Initialization ✅

**Goal:** Ensure all dependencies are installed and database is initialized

```bash
# 1. Install dependencies
pip install -r requirements.txt

# Expected output: Successfully installed streamlit, fastapi, pandas, plotly, etc.
```

```bash
# 2. Run setup script
python setup.py

# Expected output:
# 🚀 EasyView Setup
# 🔧 Initializing database...
# ✅ Database initialized successfully!
```

**Verification:**
- ✅ `data/easyview.db` file exists
- ✅ All tables created (check with: `sqlite3 data/easyview.db ".tables"`)

---

### Phase 2: Sample Data Population 📊

**Goal:** Load test data for visualization testing

```bash
python test_data.py

# Expected output:
# 🔧 Initializing database...
# 📊 Populating sample data...
# ✅ Populated data for last 7 days
#    - Staff availability: 24 hours × 7 days = 168 records
#    - Jira tickets: ~5 tickets/hour average = ~840 records
# 
# 📈 Data Verification:
#    - Staff availability records: 168
#    - Jira ticket records: 840+
# 
# ✅ Sample data created successfully!
```

**Verification:**
```bash
# Check database records
sqlite3 data/easyview.db "SELECT COUNT(*) as staff_count FROM staff_availability;"
# Should return: 168 (24 hours * 7 days)

sqlite3 data/easyview.db "SELECT COUNT(*) as ticket_count FROM jira_tickets;"
# Should return: ~800-900
```

---

### Phase 3: Backend Service Testing 🚀

**Goal:** Verify FastAPI is working and endpoints respond correctly

#### Start Backend
```bash
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload

# Expected output:
# INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

#### Test Health Endpoint
```bash
curl http://127.0.0.1:8000/health

# Expected response:
# {"status":"healthy","timestamp":"2024-01-28T10:30:45.123456"}
```

#### Test Hourly Aggregation Endpoint
```bash
curl "http://127.0.0.1:8000/aggregates/hourly-today"

# Expected response:
# [
#   {
#     "timestamp": "2024-01-28T00:00:00",
#     "hour": 0,
#     "date": "2024-01-28",
#     "available_staff": 5,
#     "new_jira_tickets": 3,
#     "load_factor": 0.6
#   },
#   ...
# ]
```

#### Test Hourly Aggregation with Date Range
```bash
curl "http://127.0.0.1:8000/aggregates/hourly?start_date=2024-01-21&end_date=2024-01-28"

# Should return 8 days × 24 hours = 192 records (with all hours represented)
```

#### Test Validation Endpoints (Mock Test)
```bash
# Note: This will fail with dummy credentials, but should test the endpoint

curl -X POST http://127.0.0.1:8000/validate/jira \
  -H "Content-Type: application/json" \
  -d '{"api_key":"test_token","domain":"test.atlassian.net"}'

# Expected response:
# {"detail":"Invalid Jira credentials"} (because credentials are fake)
```

#### Test Ingestion Endpoint
```bash
curl -X POST "http://127.0.0.1:8000/ingest/staff-availability?available_count=7"

# Expected response:
# {
#   "status": "logged",
#   "available_staff": 7,
#   "hour": 10,
#   "date": "2024-01-28"
# }
```

#### View API Documentation
Open: http://127.0.0.1:8000/docs
- ✅ Should see Swagger UI with all endpoints
- ✅ Can test endpoints interactively

---

### Phase 4: Frontend Service Testing 🎨

**Goal:** Verify Streamlit app loads and displays correctly

#### Start Streamlit
```bash
streamlit run dashboard.py

# Expected output:
# You can now view your Streamlit app in your browser.
# Local URL: http://localhost:8501
```

#### Test Main Dashboard
1. Open http://localhost:8501
2. Check sidebar components:
   - ✅ Date selection radio buttons appear
   - ✅ "Today" is selected by default
   - ✅ Date range selector works

3. Check main dashboard:
   - ✅ Title "📊 EasyView - Hourly Team Capacity Dashboard" displays
   - ✅ Plotly chart renders (might be empty if no data for today)
   - ✅ Metric cards show: Avg Staff, Total Tickets, Max Load Factor, BN hours
   - ✅ Detailed hourly table displays

4. Select "Last 7 Days":
   - ✅ Chart should populate with sample data
   - ✅ Green line (staff) should be visible
   - ✅ Blue/red bars (tickets) should be visible
   - ✅ Red bars appear when load_factor > 1

#### Test Credential Setup Page
1. Click on **Credential Setup** in sidebar
2. Verify page structure:
   - ✅ Two tabs: "Jira" and "Microsoft Graph"
   - ✅ Jira tab has domain + token inputs
   - ✅ Graph tab has token input
   - ✅ Validate buttons present

3. Test Jira validation (with invalid credentials):
   - ✅ Enter "test.atlassian.net" as domain
   - ✅ Enter "test_token" as API key
   - ✅ Click "Validate Jira"
   - ✅ Should see error: "Jira validation failed"

4. Test Graph validation (with invalid token):
   - ✅ Enter "invalid_token" as Graph token
   - ✅ Click "Validate Graph"
   - ✅ Should see error: "Graph validation failed"

---

### Phase 5: Integration Testing 🔗

**Goal:** Verify frontend and backend communicate correctly

#### Test 1: Hourly Data Fetch
1. Ensure backend is running
2. Open dashboard and select "Last 7 Days"
3. Monitor browser console (F12 → Network):
   - ✅ See GET request to `/aggregates/hourly`
   - ✅ Response status 200
   - ✅ Response includes data

#### Test 2: Data Consistency
1. Check database directly:
```bash
sqlite3 data/easyview.db \
  "SELECT date, hour, available_staff, COUNT(*) as ticket_count FROM staff_availability s \
   LEFT JOIN jira_tickets j ON s.date = j.date AND s.hour = j.hour \
   GROUP BY s.date, s.hour LIMIT 5;"
```

2. Compare with API response:
```bash
curl "http://127.0.0.1:8000/aggregates/hourly-today" | python -m json.tool
```

3. Verify:
   - ✅ Numbers match between database and API
   - ✅ Load factor is calculated correctly (tickets / staff)

#### Test 3: Session State Persistence
1. Go to Credential Setup
2. Enter dummy Jira credentials (any domain + token)
3. **Don't** validate (to test invalid creds)
4. Refresh page (F5)
5. Check:
   - ✅ Validation status should reset (re-validation needed)

---

### Phase 6: Data Accuracy Testing ✔️

**Goal:** Verify calculations and data integrity

#### Test Load Factor Calculation
```python
# Open Python shell
from core.aggregations import get_hourly_data
from datetime import datetime

data = get_hourly_data("2024-01-28", "2024-01-28")

for record in data[:3]:
    staff = record['available_staff']
    tickets = record['new_jira_tickets']
    load = record['load_factor']
    
    # Verify load factor
    if staff > 0:
        expected_load = tickets / staff
    else:
        expected_load = tickets
    
    assert abs(load - expected_load) < 0.01, f"Load factor mismatch: {load} vs {expected_load}"
    print(f"✅ Hour {record['hour']}: Load={load:.2f} (staff={staff}, tickets={tickets})")
```

#### Test Gap Filling
```python
# Verify all 24 hours exist for a date
data = get_hourly_data("2024-01-28", "2024-01-28")

hours = [record['hour'] for record in data]
expected_hours = list(range(24))

assert hours == expected_hours, f"Missing hours: {set(expected_hours) - set(hours)}"
print("✅ All 24 hours present with no gaps")
```

#### Test Date Range Handling
```python
# 7-day range should have 7 * 24 = 168 hours
data = get_hourly_data("2024-01-21", "2024-01-28")

assert len(data) == 168, f"Expected 168 hours, got {len(data)}"
print(f"✅ Correct hour count: {len(data)}")
```

---

### Phase 7: Error Handling Testing 🚨

**Goal:** Verify graceful error handling

#### Test 1: Invalid Date Format
```bash
curl "http://127.0.0.1:8000/aggregates/hourly?start_date=01-28-2024&end_date=01-28-2024"

# Expected response:
# {"detail":"Invalid date format. Use YYYY-MM-DD"}
```

#### Test 2: Database Connection Loss (Simulated)
```bash
# Kill database file temporarily
rm data/easyview.db

# Try to access API
curl http://127.0.0.1:8000/aggregates/hourly-today

# Should either:
# - Re-create database and return empty results, or
# - Return error (both are acceptable)

# Restore with:
python setup.py
```

#### Test 3: Missing Credentials
```bash
# In Streamlit, try to validate with empty inputs
# Click "Validate Jira" without entering domain
# ✅ Should show error: "Please enter both domain and API token"
```

---

## 📋 Test Checklist

### Installation
- [ ] `pip install -r requirements.txt` completes successfully
- [ ] No dependency conflicts
- [ ] All packages listed in requirements.txt are installed

### Initialization
- [ ] `python setup.py` runs without errors
- [ ] `data/easyview.db` file created
- [ ] Database schema tables exist:
  - [ ] `staff_availability`
  - [ ] `jira_tickets`
  - [ ] `credentials`

### Sample Data
- [ ] `python test_data.py` runs successfully
- [ ] 168 staff records created (7 days × 24 hours)
- [ ] 800+ ticket records created
- [ ] Data verification shows both tables populated

### Backend API
- [ ] FastAPI starts on port 8000
- [ ] Health check endpoint responds
- [ ] Hourly aggregation endpoint returns data
- [ ] Date range endpoint works
- [ ] Ingestion endpoints accept POST requests
- [ ] Validation endpoints test credentials
- [ ] Swagger UI accessible at `/docs`

### Frontend UI
- [ ] Streamlit starts on port 8501
- [ ] Main dashboard page loads
- [ ] Sidebar date controls appear
- [ ] Plotly chart renders
- [ ] Metric cards display values
- [ ] Detailed data table shows rows

### Credential Setup
- [ ] Credential Setup page accessible
- [ ] Jira tab displays domain + token inputs
- [ ] Graph tab displays token input
- [ ] Validate buttons are functional
- [ ] Session state stores validated status
- [ ] Error messages display for invalid creds

### Data Accuracy
- [ ] Load factor calculated correctly
- [ ] All 24 hours represented (no gaps)
- [ ] Date range includes all days
- [ ] Bottleneck detection (red bars when load > 1)
- [ ] Metrics calculated correctly

### Integration
- [ ] Frontend fetches data from backend
- [ ] Data matches between database and API
- [ ] No CORS errors in console
- [ ] Session state persists across reruns

### Error Handling
- [ ] Invalid date format returns error
- [ ] Missing credentials show validation error
- [ ] Graceful degradation if backend unavailable
- [ ] No unhandled exceptions in logs

---

## 🐛 Debugging Guide

### Problem: "Connection refused" on API calls
```bash
# Solution 1: Ensure backend is running
python -m uvicorn backend.main:app --reload

# Solution 2: Check port is not in use
netstat -ano | findstr :8000

# Solution 3: Check firewall settings
```

### Problem: Chart is empty on dashboard
```bash
# Possible causes:
# 1. No data for selected date
# 2. Backend not responding
# 3. Date format incorrect

# Solution:
# - Use "Last 7 Days" if sample data loaded
# - Check backend logs for errors
# - Verify date format YYYY-MM-DD
```

### Problem: Credentials won't validate
```bash
# Verify backend is running and reachable
curl http://127.0.0.1:8000/health

# Check if credentials are actually valid
# Jira: https://id.atlassian.com/manage-profile/security/api-tokens
# Graph: https://developer.microsoft.com/graph/graph-explorer
```

### Problem: Database locked error
```bash
# Solution: Close all connections and delete database
rm data/easyview.db
python setup.py
```

---

## ✅ Success Criteria

All tests pass when:

1. **Installation & Setup**: All files created, dependencies installed, database initialized
2. **Backend**: API endpoints respond correctly, data is consistent
3. **Frontend**: UI renders correctly, charts display properly
4. **Integration**: Frontend and backend communicate successfully
5. **Accuracy**: Calculations are correct, no data gaps
6. **Error Handling**: Errors are caught and displayed gracefully

---

**You're ready to deploy when all checkboxes above are checked! ✅**
