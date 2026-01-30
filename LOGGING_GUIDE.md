# EasyView Logging Guide

## Overview

The EasyView application now includes comprehensive logging that helps you understand what's happening at every step. Logs are output to both the **console (terminal)** and a **log file** for persistent storage.

---

## Where Logs Appear

### 1. Console Output
When you run `streamlit run app.py`, logs appear in real-time in your terminal:

```bash
D:\HourView> python -m streamlit run app.py
2026-01-29 21:05:35,457 - __main__ - INFO - =====================================
2026-01-29 21:05:35,462 - __main__ - INFO - EasyView Application Started
2026-01-29 21:05:35,468 - __main__ - INFO - Timestamp: 2026-01-29T21:05:35.468479
```

### 2. Log File
All logs are also saved to: `d:\HourView\easyview.log`

You can view this file anytime to see the complete history of what happened.

---

## Log Format

Each log entry has this format:
```
TIMESTAMP - MODULE - LEVEL - MESSAGE

Example:
2026-01-29 21:05:35,457 - __main__ - INFO - EasyView Application Started
```

**Components:**
- **TIMESTAMP**: Date and time (YYYY-MM-DD HH:MM:SS,milliseconds)
- **MODULE**: Which module generated the log (usually `__main__` for app.py)
- **LEVEL**: Severity level (DEBUG, INFO, WARNING, ERROR)
- **MESSAGE**: What happened

---

## Log Levels Explained

### 🟢 DEBUG
```
2026-01-29 21:05:35,485 - __main__ - DEBUG - Session: show_login initialized
```
**What:** Detailed diagnostic information  
**When:** During routine operations, state changes, checks  
**Action:** Usually just for developers debugging issues

### 🔵 INFO
```
2026-01-29 21:05:35,486 - __main__ - INFO - Session: current_page initialized to 'landing'
```
**What:** Important event occurred  
**When:** App starts, user logs in/out, state changes  
**Action:** Good for understanding the flow of app execution

### 🟡 WARNING
```
2026-01-29 21:05:48,237 - __main__ - WARNING - Google credentials NOT found in secrets - Using DEMO MODE
```
**What:** Something unexpected but not critical  
**When:** Missing configuration, falling back to defaults  
**Action:** Check if you intended this (e.g., do you really want demo mode?)

### 🔴 ERROR
```
2026-01-29 21:05:48,240 - __main__ - ERROR - Google authentication error: Connection refused
```
**What:** Something went wrong  
**When:** Authentication failed, file not found, network error  
**Action:** Requires attention - something didn't work as expected

---

## Example: User Authentication Flow

When a user signs in, here's what you'd see in the logs:

### Step 1: User Clicks "Get Started"
```
2026-01-29 21:05:42,123 - __main__ - INFO - User clicked 'Get Started' button - showing login section
2026-01-29 21:05:42,125 - __main__ - DEBUG - Initializing session state
2026-01-29 21:05:42,126 - __main__ - INFO - Session: is_authenticated initialized to False
```

### Step 2: Page Scrolls (JavaScript)
Browser console shows:
```
Scrolled to sign-in section
```

### Step 3: User Clicks "Sign in with Google"
```
2026-01-29 21:05:48,234 - __main__ - INFO - User clicked 'Sign in with Google' button
```

### Step 4: Google Authentication Logic Runs
```
2026-01-29 21:05:48,235 - __main__ - INFO - ============================================================
2026-01-29 21:05:48,236 - __main__ - INFO - Google Authentication Attempt Started
2026-01-29 21:05:48,237 - __main__ - DEBUG - Checking for Google credentials in secrets
2026-01-29 21:05:48,238 - __main__ - WARNING - Google credentials NOT found in secrets - Using DEMO MODE
```

### Step 5: Authentication Succeeds (Demo Mode)
```
2026-01-29 21:05:48,239 - __main__ - INFO - Demo mode authentication successful for Google
2026-01-29 21:05:48,240 - __main__ - INFO - Authentication completed - rerunning app
2026-01-29 21:05:48,241 - __main__ - INFO - ============================================================
```

### Step 6: Sidebar Appears
User sees sidebar with navigation options.

---

## Common Log Scenarios

### Scenario 1: Missing Secrets File

**Logs you'll see:**
```
2026-01-29 21:05:48,237 - __main__ - WARNING - Google credentials NOT found in secrets - Using DEMO MODE
```

**What happened:** User clicked sign-in but no `.streamlit/secrets.toml` file  
**What the app does:** Shows friendly error message, falls back to demo mode  
**What you should do:** Create `.streamlit/secrets.toml` with real OAuth credentials if you want real authentication

---

### Scenario 2: Successful Demo Mode Authentication

**Logs you'll see:**
```
2026-01-29 21:05:48,237 - __main__ - WARNING - Google credentials NOT found in secrets - Using DEMO MODE
2026-01-29 21:05:48,239 - __main__ - INFO - Demo mode authentication successful for Google
```

**What happened:** User signed in successfully with demo credentials  
**What the app does:** Authenticates user, shows dashboard  
**What you should do:** Nothing - this is expected behavior for development

---

### Scenario 3: User Logs Out

**Logs you'll see:**
```
2026-01-29 21:05:55,100 - __main__ - INFO - ============================================================
2026-01-29 21:05:55,101 - __main__ - INFO - User Logout Initiated
2026-01-29 21:05:55,102 - __main__ - INFO - Logged out user: user@example.com
2026-01-29 21:05:55,103 - __main__ - INFO - Session state cleared - rerunning app
2026-01-29 21:05:55,104 - __main__ - INFO - ============================================================
```

**What happened:** User clicked logout button  
**What the app does:** Clears session, returns to landing page  
**What you should do:** Nothing - logout was successful

---

### Scenario 4: Authentication with Real Credentials

**Logs you'll see (if secrets.toml exists):**
```
2026-01-29 21:05:48,236 - __main__ - INFO - Google Authentication Attempt Started
2026-01-29 21:05:48,237 - __main__ - DEBUG - Checking for Google credentials in secrets
2026-01-29 21:05:48,238 - __main__ - INFO - Google credentials found - authenticating user
2026-01-29 21:05:48,239 - __main__ - INFO - Real Google authentication configured
2026-01-29 21:05:48,240 - __main__ - INFO - Authentication completed - rerunning app
```

**What happened:** Real OAuth credentials found and used  
**What the app does:** Authenticates with real Google OAuth  
**What you should do:** User is now authenticated with real credentials

---

## How to Read Log Files

### Option 1: View in Terminal
```bash
# See last 20 lines
tail -n 20 d:\HourView\easyview.log

# See entire file
cat d:\HourView\easyview.log

# Follow logs in real-time
tail -f d:\HourView\easyview.log
```

### Option 2: Open in Text Editor
1. Open `d:\HourView\easyview.log` with Notepad, VSCode, or any text editor
2. Scroll to the bottom to see the most recent events
3. Search for keywords like "ERROR", "WARNING", "Google", etc.

### Option 3: View in VS Code
1. Open VS Code
2. File → Open → `d:\HourView\easyview.log`
3. Use Ctrl+F to search for specific events

---

## Filtering Logs

You might want to focus on specific events. Here are common searches:

### Find All Authentication Attempts
```
Search for: "Authentication Attempt"
```

### Find All Warnings
```
Search for: "WARNING"
```

### Find All Errors
```
Search for: "ERROR"
```

### Find Specific User Actions
```
Search for: "clicked"
```

### Find Session Changes
```
Search for: "Session:"
```

---

## Troubleshooting with Logs

### Problem: App shows "No secrets files found" error

**Check the logs:**
```
2026-01-29 21:05:48,237 - __main__ - WARNING - Google credentials NOT found in secrets - Using DEMO MODE
```

**What it means:** Your `.streamlit/secrets.toml` file doesn't exist or is in the wrong location

**How to fix:**
1. Create file `d:\HourView\.streamlit\secrets.toml`
2. Copy content from `d:\HourView\.streamlit\secrets.toml.template`
3. Fill in your real OAuth credentials
4. Restart the app

---

### Problem: Authentication seems to hang

**Check the logs:**
```
2026-01-29 21:05:48,236 - __main__ - INFO - Google Authentication Attempt Started
... (no completion message after 5+ seconds)
```

**What it means:** Authentication is stuck or taking too long

**How to fix:**
1. Check your internet connection
2. Verify OAuth credentials are correct
3. Check if the OAuth provider's API is responding
4. Look for ERROR messages in the logs

---

### Problem: User can see sidebar before authenticating

**This should NOT happen** - if it does:

**Check the logs:**
```
2026-01-29 21:05:35,486 - __main__ - INFO - Session: is_authenticated initialized to False
```

Should show `False`, not `True`. If it shows `True`, the authentication check failed.

---

## Log Rotation (For Production)

In production, logs can grow very large. Here's a simple log rotation strategy:

### Automated Log Rotation
Add this to the top of `app.py`:

```python
from logging.handlers import RotatingFileHandler

# Rotate logs when they reach 5MB, keep 5 backup files
handler = RotatingFileHandler(
    'easyview.log',
    maxBytes=5*1024*1024,  # 5MB
    backupCount=5  # Keep easyview.log.1, .2, .3, .4, .5
)
logger.addHandler(handler)
```

This automatically creates backup files like:
- `easyview.log` (current)
- `easyview.log.1` (previous)
- `easyview.log.2` (older)
- etc.

---

## Summary

| Feature | Status | Details |
|---------|--------|---------|
| Console logging | ✅ | Real-time output to terminal |
| File logging | ✅ | Persistent logs in easyview.log |
| Log levels | ✅ | DEBUG, INFO, WARNING, ERROR |
| Authentication logging | ✅ | All auth events tracked |
| User action logging | ✅ | Button clicks, state changes |
| Error logging | ✅ | Detailed error messages |
| Session logging | ✅ | All session changes tracked |

---

**Logging enabled as of:** January 29, 2026  
**Log file location:** `d:\HourView\easyview.log`  
**Console logs:** Terminal output while running `streamlit run app.py`
