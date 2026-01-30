"""Enhanced Credential Setup page for Jira and MS Graph integration."""

import streamlit as st
from core.credential_validators import validate_ms_graph, validate_jira
from datetime import datetime

# ============================================================================
# AUTHENTICATION CHECK - Only show this page if user is authenticated
# ============================================================================

if "is_authenticated" not in st.session_state or not st.session_state.is_authenticated:
    st.error("❌ **Access Denied**\n\nPlease sign in first to access this page.")
    st.stop()

st.set_page_config(page_title="Credential Setup", layout="wide")

st.title("🔐 Credential Setup")

st.markdown("""
This page allows you to securely configure credentials for integrating with:
- **Microsoft Graph API** - For MS Teams and Shifts data
- **Jira API** - For issue tracking and project data
""")

# Initialize session state
def init_session_state():
    """Initialize all session state variables."""
    # MS Graph credentials
    if "msgraph_tenant_id" not in st.session_state:
        st.session_state.msgraph_tenant_id = ""
    if "msgraph_client_id" not in st.session_state:
        st.session_state.msgraph_client_id = ""
    if "msgraph_client_secret" not in st.session_state:
        st.session_state.msgraph_client_secret = ""
    if "msgraph_team_id" not in st.session_state:
        st.session_state.msgraph_team_id = ""
    if "msgraph_validated" not in st.session_state:
        st.session_state.msgraph_validated = False
    if "msgraph_validation_time" not in st.session_state:
        st.session_state.msgraph_validation_time = None
    
    # Jira credentials
    if "jira_url" not in st.session_state:
        st.session_state.jira_url = ""
    if "jira_project_key" not in st.session_state:
        st.session_state.jira_project_key = ""
    if "jira_username" not in st.session_state:
        st.session_state.jira_username = ""
    if "jira_api_token" not in st.session_state:
        st.session_state.jira_api_token = ""
    if "jira_validated" not in st.session_state:
        st.session_state.jira_validated = False
    if "jira_validation_time" not in st.session_state:
        st.session_state.jira_validation_time = None

init_session_state()

# Create tabs
tab_graph, tab_jira = st.tabs(["Microsoft Graph", "Jira"])

# ============================================================================
# MICROSOFT GRAPH TAB
# ============================================================================

with tab_graph:
    st.header("Microsoft Graph Configuration")
    
    st.markdown("""
    Configure credentials for Microsoft Graph API to access Teams, Shifts, and user data.
    
    **Prerequisites:**
    - Azure AD Application Registration
    - Client Credentials (not user credentials)
    """)
    
    # CONNECTION SECTION
    st.subheader("🔗 Connection Settings")
    
    conn_col1, conn_col2 = st.columns(2)
    
    with conn_col1:
        st.markdown("##### Tenant ID")
        st.markdown('<span style="font-size: 12px; color: gray;">Found in Azure App Registration → Overview</span>', unsafe_allow_html=True)
        tenant_id = st.text_input(
            "Tenant ID (Directory ID)",
            value=st.session_state.msgraph_tenant_id,
            placeholder="e.g., 12345678-1234-1234-1234-123456789012",
            key="input_tenant_id"
        )
        st.session_state.msgraph_tenant_id = tenant_id
    
    with conn_col2:
        st.markdown("##### Client ID")
        st.markdown('<span style="font-size: 12px; color: gray;">Application ID from Azure App Registration</span>', unsafe_allow_html=True)
        client_id = st.text_input(
            "Client ID (Application ID)",
            value=st.session_state.msgraph_client_id,
            placeholder="e.g., 12345678-1234-1234-1234-123456789012",
            key="input_client_id"
        )
        st.session_state.msgraph_client_id = client_id
    
    # SECURITY SECTION
    st.subheader("🔒 Security Credentials")
    
    client_secret = st.text_input(
        "Client Secret",
        value=st.session_state.msgraph_client_secret,
        type="password",
        placeholder="Created under Certificates & secrets",
        key="input_client_secret",
        help="This secret is created in Azure App Registration under 'Certificates & secrets'"
    )
    st.session_state.msgraph_client_secret = client_secret
    
    # SCOPE SECTION
    st.subheader("🎯 Scope Settings")
    
    team_id = st.text_input(
        "Team ID",
        value=st.session_state.msgraph_team_id,
        placeholder="Leave empty to validate credentials only, or enter Team ID to verify team access",
        key="input_team_id",
        help="The specific Microsoft Team where the Shift schedule lives. Optional for validation."
    )
    st.session_state.msgraph_team_id = team_id
    
    # VALIDATION & SAVE SECTION
    st.divider()
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col1:
        if st.button("🔍 Save & Validate", key="btn_graph_validate", use_container_width=True):
            if not tenant_id or not client_id or not client_secret:
                st.error("❌ Please fill in all required fields: Tenant ID, Client ID, and Client Secret")
            else:
                with st.spinner("Validating MS Graph credentials..."):
                    success, message = validate_ms_graph(tenant_id, client_id, client_secret, team_id)
                    
                    if success:
                        st.session_state.msgraph_validated = True
                        st.session_state.msgraph_validation_time = datetime.now()
                        st.success(message)
                        st.balloons()
                    else:
                        st.session_state.msgraph_validated = False
                        st.error(message)
    
    with col3:
        if st.session_state.msgraph_validated:
            validated_time = st.session_state.msgraph_validation_time.strftime("%H:%M:%S") if st.session_state.msgraph_validation_time else ""
            st.success(f"✅ Validated at {validated_time}")
        else:
            st.info("⏳ Not yet validated")
    
    # HELP SECTION
    st.divider()
    st.subheader("📖 How to Get MS Graph Credentials")
    
    with st.expander("Step-by-step guide", expanded=False):
        st.markdown("""
        ### 1. Create an Azure AD Application
        1. Go to [Azure Portal](https://portal.azure.com)
        2. Search for "App registrations"
        3. Click "New registration"
        4. Name: "EasyView" (or your app name)
        5. Click "Register"
        
        ### 2. Get Credentials
        1. In your app, go to **Overview** → Copy **Application (client) ID** → This is your **Client ID**
        2. In your app, go to **Overview** → Copy **Directory (tenant) ID** → This is your **Tenant ID**
        3. Go to **Certificates & secrets** → Click "New client secret"
        4. Set expiration and copy the **Value** → This is your **Client Secret**
        
        ### 3. Grant API Permissions
        1. Go to **API permissions**
        2. Click "Add a permission"
        3. Select "Microsoft Graph"
        4. Choose "Application permissions"
        5. Search for and select:
           - `Team.Read.All` (read teams)
           - `TeamMember.Read.All` (read team members)
           - `Schedule.Read.All` (read shift schedules)
        6. Click "Grant admin consent"
        
        ### 4. Get Team ID
        1. In Microsoft Teams, open the Team you want
        2. Click "⋯" (More options) → "Get link to team"
        3. Copy the team ID from the URL: `https://teams.microsoft.com/l/team/19%3a...`
        4. The part after `19%3a` is your Team ID
        """)


# ============================================================================
# JIRA TAB
# ============================================================================

with tab_jira:
    st.header("Jira Configuration")
    
    st.markdown("""
    Configure credentials for Jira API to track issues and manage projects.
    
    **Prerequisites:**
    - Jira Cloud instance (or self-hosted)
    - Jira API Token (generated from your Atlassian account)
    """)
    
    # CONNECTION SECTION
    st.subheader("🔗 Connection Settings")
    
    jira_url = st.text_input(
        "Jira URL",
        value=st.session_state.jira_url,
        placeholder="e.g., https://company.atlassian.net or https://jira.example.com",
        key="input_jira_url",
        help="The base URL of your Jira instance (Cloud or self-hosted)"
    )
    st.session_state.jira_url = jira_url
    
    # SECURITY SECTION
    st.subheader("🔒 Authentication Credentials")
    
    auth_col1, auth_col2 = st.columns(2)
    
    with auth_col1:
        st.markdown("##### Username (Email)")
        st.markdown('<span style="font-size: 12px; color: gray;">Your Jira account email</span>', unsafe_allow_html=True)
        username = st.text_input(
            "Username (Email)",
            value=st.session_state.jira_username,
            placeholder="e.g., your.email@company.com",
            key="input_jira_username"
        )
        st.session_state.jira_username = username
    
    with auth_col2:
        st.markdown("##### API Token")
        st.markdown('<span style="font-size: 12px; color: gray;">Generated from Atlassian account</span>', unsafe_allow_html=True)
        api_token = st.text_input(
            "API Token",
            value=st.session_state.jira_api_token,
            type="password",
            placeholder="Created at id.atlassian.com/manage-profile/security/api-tokens",
            key="input_jira_token",
            help="Your personal API token from Atlassian"
        )
        st.session_state.jira_api_token = api_token
    
    # SCOPE SECTION
    st.subheader("🎯 Scope Settings")
    
    project_key = st.text_input(
        "Project Key",
        value=st.session_state.jira_project_key,
        placeholder="e.g., PROJ or EASYVIEW",
        key="input_jira_project",
        help="The key of your Jira project (uppercase). Optional for validation."
    )
    st.session_state.jira_project_key = project_key
    
    # VALIDATION & SAVE SECTION
    st.divider()
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col1:
        if st.button("🔍 Save & Validate", key="btn_jira_validate", use_container_width=True):
            if not jira_url or not username or not api_token:
                st.error("❌ Please fill in all required fields: Jira URL, Username, and API Token")
            else:
                with st.spinner("Validating Jira credentials..."):
                    success, message = validate_jira(jira_url, username, api_token, project_key)
                    
                    if success:
                        st.session_state.jira_validated = True
                        st.session_state.jira_validation_time = datetime.now()
                        st.success(message)
                        st.balloons()
                    else:
                        st.session_state.jira_validated = False
                        st.error(message)
    
    with col3:
        if st.session_state.jira_validated:
            validated_time = st.session_state.jira_validation_time.strftime("%H:%M:%S") if st.session_state.jira_validation_time else ""
            st.success(f"✅ Validated at {validated_time}")
        else:
            st.info("⏳ Not yet validated")
    
    # HELP SECTION
    st.divider()
    st.subheader("📖 How to Get Jira Credentials")
    
    with st.expander("Step-by-step guide", expanded=False):
        st.markdown("""
        ### 1. Get Your Jira URL
        - **Cloud**: `https://company.atlassian.net`
        - **Self-hosted**: `https://jira.example.com`
        
        ### 2. Generate API Token
        1. Go to [Atlassian Account](https://id.atlassian.com/manage-profile/security/api-tokens)
        2. Click "Create API token"
        3. Name it "EasyView"
        4. Copy the token and paste it above
        
        ### 3. Find Project Key
        1. In Jira, go to your project
        2. Click "Settings" (gear icon)
        3. Look for "Project key" (usually visible on main project page)
        4. It's usually uppercase, like "PROJ" or "EASYVIEW"
        
        ### 4. Test Your Credentials
        - Use the "Save & Validate" button below to test the connection
        - You should see a success message with your username
        """)


# ============================================================================
# SUMMARY SECTION
# ============================================================================

st.divider()
st.subheader("📊 Configuration Summary")

summary_col1, summary_col2 = st.columns(2)

with summary_col1:
    st.metric(
        label="Microsoft Graph",
        value="✅ Ready" if st.session_state.msgraph_validated else "⏳ Pending",
        delta="Validated" if st.session_state.msgraph_validated else "Not validated"
    )

with summary_col2:
    st.metric(
        label="Jira",
        value="✅ Ready" if st.session_state.jira_validated else "⏳ Pending",
        delta="Validated" if st.session_state.jira_validated else "Not validated"
    )

if st.session_state.msgraph_validated and st.session_state.jira_validated:
    st.success("""
    ✅ **Both services configured and validated!**
    
    You can now:
    1. Go to the **Dashboard** to view hourly team capacity data
    2. Use both **MS Graph** and **Jira** integrations
    3. See real-time issue tracking and staff availability
    """)
elif st.session_state.msgraph_validated or st.session_state.jira_validated:
    st.info("""
    ℹ️ **One service is configured**
    
    Complete the configuration for the other service to unlock all features.
    """)
else:
    st.info("""
    ℹ️ **Setup Required**
    
    Please configure and validate at least one service to start using EasyView.
    """)

# Footer
st.divider()
st.markdown("""
<small>
**Security Note:** Your credentials are stored securely in this session and are not shared with any third parties. 
Always use API tokens/secrets, never your actual passwords.
</small>
""", unsafe_allow_html=True)
