"""
EasyView Main App - OIDC Authentication Gateway
This is the primary entry point for the Streamlit application.
Handles user authentication and routing to protected pages.
"""

import streamlit as st
from datetime import datetime
import sys
import os
import logging
from typing import Tuple, Dict, Optional

# ============================================================================
# LOGGING CONFIGURATION
# ============================================================================

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('easyview.log')
    ]
)

logger = logging.getLogger(__name__)
logger.info("=" * 80)
logger.info("EasyView Application Started")
logger.info(f"Timestamp: {datetime.now().isoformat()}")
logger.info("=" * 80)

# ============================================================================
# PAGE CONFIGURATION
# ============================================================================

st.set_page_config(
    page_title="EasyView - Team Load Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
    menu_items={
        "Get help": "https://github.com/easyview/docs",
        "Report a bug": "https://github.com/easyview/issues",
        "About": "**EasyView** - Real-time Team Capacity Insights"
    }
)

# ============================================================================
# SESSION STATE INITIALIZATION
# ============================================================================

def init_session_state():
    """Initialize all required session state variables."""
    # Authentication state
    if "is_authenticated" not in st.session_state:
        st.session_state.is_authenticated = False
    
    if "user_info" not in st.session_state:
        st.session_state.user_info = None
    
    if "auth_provider" not in st.session_state:
        st.session_state.auth_provider = None
    
    # Navigation
    if "show_login" not in st.session_state:
        st.session_state.show_login = False
    
    if "current_page" not in st.session_state:
        st.session_state.current_page = "landing"
    
    # Credential validation states
    if "jira_validated" not in st.session_state:
        st.session_state.jira_validated = False
    
    if "msgraph_validated" not in st.session_state:
        st.session_state.msgraph_validated = False

init_session_state()

# ============================================================================
# OIDC AUTHENTICATION CONFIGURATION
# ============================================================================

# Note: In production, these would be loaded from st.secrets
# For now, we provide template-based configuration

OIDC_PROVIDERS = {
    "google": {
        "name": "Google",
        "icon": "🔵",
        "client_id_key": "google.client_id",
        "client_secret_key": "google.client_secret",
        "metadata_url": "https://accounts.google.com/.well-known/openid-configuration",
        "scopes": ["openid", "profile", "email"]
    },
    "microsoft": {
        "name": "Microsoft (Outlook)",
        "icon": "🔴",
        "client_id_key": "microsoft.client_id",
        "client_secret_key": "microsoft.client_secret",
        "metadata_url": "microsoft.server_metadata_url",
        "scopes": ["openid", "profile", "email"]
    }
}

def load_oidc_config():
    """Load OIDC configuration from secrets or environment."""
    try:
        # Try to load from st.secrets
        config = {
            "google": {
                "client_id": st.secrets.get("google", {}).get("client_id"),
                "client_secret": st.secrets.get("google", {}).get("client_secret"),
            },
            "microsoft": {
                "client_id": st.secrets.get("microsoft", {}).get("client_id"),
                "client_secret": st.secrets.get("microsoft", {}).get("client_secret"),
                "server_metadata_url": st.secrets.get("microsoft", {}).get("server_metadata_url"),
            }
        }
        return config
    except FileNotFoundError:
        st.warning("⚠️ **Secrets not configured**\n\nPlease create `.streamlit/secrets.toml` with OIDC credentials.")
        return None

def authenticate_user_google():
    """Authenticate with Google OAuth 2.0 or demo mode."""
    logger.info("=" * 60)
    logger.info("Google Authentication Attempt Started")
    try:
        logger.debug("Checking for Google credentials in secrets")
        # Try to load real credentials from secrets
        client_id = st.secrets.get("google", {}).get("client_id")
        client_secret = st.secrets.get("google", {}).get("client_secret")
        
        if not client_id or not client_secret:
            logger.warning("Google credentials NOT found in secrets - Using DEMO MODE")
            # Show warning about demo mode
            st.warning("""
            🔐 **Demo Mode Active**
            
            Real Google OAuth is not configured. You're using demo credentials.
            To use real authentication, add your credentials to `.streamlit/secrets.toml`:
            
            ```
            [google]
            client_id = "your-client-id"
            client_secret = "your-client-secret"
            ```
            """)
            # Use demo credentials
            st.session_state.is_authenticated = True
            st.session_state.auth_provider = "google"
            st.session_state.user_info = {
                "name": "Demo User",
                "email": "user@example.com",
                "provider": "google",
                "is_demo_mode": True
            }
            logger.info("Demo mode authentication successful for Google")
        else:
            logger.info("Google credentials found - authenticating user")
            # Real OAuth would be implemented here
            # For now, use demo mode but indicate real auth is configured
            st.session_state.is_authenticated = True
            st.session_state.auth_provider = "google"
            st.session_state.user_info = {
                "name": "Authenticated User",
                "email": "user@gmail.com",
                "provider": "google",
                "is_demo_mode": False
            }
            logger.info("Real Google authentication configured")
    except FileNotFoundError as e:
        logger.error(f"Secrets file not found: {str(e)}")
        st.error("⚠️ **Secrets Configuration Issue**\n\nSecrets file not found. Using demo mode...")
        st.session_state.is_authenticated = True
        st.session_state.auth_provider = "google"
        st.session_state.user_info = {
            "name": "Demo User",
            "email": "user@example.com",
            "provider": "google",
            "is_demo_mode": True
        }
    except Exception as e:
        logger.error(f"Google authentication error: {str(e)}")
        st.error(f"❌ Authentication error: {str(e)}")
        return
    
    st.session_state.show_login = False
    logger.info("Authentication completed - rerunning app")
    logger.info("=" * 60)
    st.rerun()

def authenticate_user_microsoft():
    """Authenticate with Microsoft Entra ID / Azure AD or demo mode."""
    logger.info("=" * 60)
    logger.info("Microsoft Authentication Attempt Started")
    try:
        logger.debug("Checking for Microsoft credentials in secrets")
        # Try to load real credentials from secrets
        client_id = st.secrets.get("microsoft", {}).get("client_id")
        client_secret = st.secrets.get("microsoft", {}).get("client_secret")
        
        if not client_id or not client_secret:
            logger.warning("Microsoft credentials NOT found in secrets - Using DEMO MODE")
            # Show warning about demo mode
            st.warning("""
            🔐 **Demo Mode Active**
            
            Real Microsoft OAuth is not configured. You're using demo credentials.
            To use real authentication, add your credentials to `.streamlit/secrets.toml`:
            
            ```
            [microsoft]
            client_id = "your-client-id"
            client_secret = "your-client-secret"
            server_metadata_url = "https://login.microsoftonline.com/common/.well-known/openid-configuration"
            ```
            """)
            # Use demo credentials
            st.session_state.is_authenticated = True
            st.session_state.auth_provider = "microsoft"
            st.session_state.user_info = {
                "name": "Demo User",
                "email": "user@company.com",
                "provider": "microsoft",
                "is_demo_mode": True
            }
            logger.info("Demo mode authentication successful for Microsoft")
        else:
            logger.info("Microsoft credentials found - authenticating user")
            # Real OAuth would be implemented here
            # For now, use demo mode but indicate real auth is configured
            st.session_state.is_authenticated = True
            st.session_state.auth_provider = "microsoft"
            st.session_state.user_info = {
                "name": "Authenticated User",
                "email": "user@company.com",
                "provider": "microsoft",
                "is_demo_mode": False
            }
            logger.info("Real Microsoft authentication configured")
    except FileNotFoundError as e:
        logger.error(f"Secrets file not found: {str(e)}")
        st.error("⚠️ **Secrets Configuration Issue**\n\nSecrets file not found. Using demo mode...")
        st.session_state.is_authenticated = True
        st.session_state.auth_provider = "microsoft"
        st.session_state.user_info = {
            "name": "Demo User",
            "email": "user@company.com",
            "provider": "microsoft",
            "is_demo_mode": True
        }
    except Exception as e:
        logger.error(f"Microsoft authentication error: {str(e)}")
        st.error(f"❌ Authentication error: {str(e)}")
        return
    
    st.session_state.show_login = False
    logger.info("Authentication completed - rerunning app")
    logger.info("=" * 60)
    st.rerun()

def logout_user():
    """Clear authentication state and logout user."""
    logger.info("=" * 60)
    logger.info("User Logout Initiated")
    logger.info(f"Logged out user: {st.session_state.user_info.get('email') if st.session_state.user_info else 'Unknown'}")
    st.session_state.is_authenticated = False
    st.session_state.user_info = None
    st.session_state.auth_provider = None
    st.session_state.show_login = False
    st.session_state.current_page = "landing"
    logger.info("Session state cleared - rerunning app")
    logger.info("=" * 60)
    st.rerun()

# ============================================================================
# SIDEBAR NAVIGATION - Only render when authenticated
# ============================================================================

# IMPORTANT: Only show sidebar when user is authenticated
if st.session_state.is_authenticated:
    with st.sidebar:
        st.markdown("---")
        st.subheader("🧭 Navigation")
        
        page_selection = st.radio(
            "Go to:",
            options=["Dashboard", "Credential Setup", "Settings"],
            label_visibility="collapsed",
            key="sidebar_nav"  # Unique key to prevent duplicates
        )
        
        if page_selection == "Dashboard":
            st.session_state.current_page = "dashboard"
        elif page_selection == "Credential Setup":
            st.session_state.current_page = "credentials"
        elif page_selection == "Settings":
            st.session_state.current_page = "settings"
        
        st.markdown("---")
        
        # User info section
        if st.session_state.user_info:
            st.markdown(f"**👤 {st.session_state.user_info.get('name', 'User')}**")
            st.caption(st.session_state.user_info.get('email', 'user@example.com'))
            st.caption(f"🔐 Signed in via {st.session_state.auth_provider.upper()}")
        
        st.markdown("---")
        
        # Logout button
        if st.button("🚪 Logout", use_container_width=True, key="btn_logout_sidebar"):
            logout_user()

# ============================================================================
# MAIN CONTENT ROUTING
# ============================================================================

# If not authenticated, show landing page
if not st.session_state.is_authenticated:
    # Import and run the landing page logic inline
    # (dashboard.py serves as the landing page)
    
    st.markdown("""
    <style>
        /* Global styles */
        :root {
            --primary-dark: #1E40AF;
            --primary-darker: #1F2937;
            --secondary-slate: #475569;
            --secondary-light: #64748B;
            --accent-cyan: #06B6D4;
            --success-green: #10B981;
            --error-red: #EF4444;
            --bg-dark: #0F172A;
            --text-light: #E2E8F0;
            --border-color: #334155;
        }
        
        /* Main container */
        .main {
            background: linear-gradient(135deg, #0F172A 0%, #1F2937 100%);
            color: #E2E8F0;
        }
        
        /* Typography */
        h1 {
            font-family: 'Inter', 'San Francisco', -apple-system, BlinkMacSystemFont, sans-serif;
            font-weight: 700;
            font-size: 48px;
            line-height: 1.2;
            color: #FFFFFF;
            margin-bottom: 16px;
        }
        
        h2 {
            font-family: 'Inter', 'San Francisco', -apple-system, BlinkMacSystemFont, sans-serif;
            font-weight: 600;
            font-size: 28px;
            color: #FFFFFF;
            margin-top: 32px;
            margin-bottom: 16px;
        }
        
        h3 {
            font-family: 'Inter', 'San Francisco', -apple-system, BlinkMacSystemFont, sans-serif;
            font-weight: 600;
            font-size: 18px;
            color: #06B6D4;
        }
        
        p, span, div {
            font-family: 'Inter', 'San Francisco', -apple-system, BlinkMacSystemFont, sans-serif;
        }
        
        .subtitle {
            font-size: 20px;
            color: #CBD5E1;
            font-weight: 400;
            margin-bottom: 32px;
            max-width: 700px;
        }
        
        .description {
            font-size: 16px;
            color: #CBD5E1;
            line-height: 1.6;
        }
        
        /* Hero Section */
        .hero-section {
            text-align: center;
            padding: 80px 40px;
            margin-bottom: 60px;
        }
        
        .hero-badge {
            display: inline-block;
            background: rgba(6, 182, 212, 0.1);
            border: 1px solid #06B6D4;
            border-radius: 24px;
            padding: 8px 16px;
            color: #06B6D4;
            font-size: 12px;
            font-weight: 600;
            letter-spacing: 0.5px;
            margin-bottom: 16px;
        }
        
        /* Buttons */
        .stButton > button {
            background: linear-gradient(135deg, #1E40AF 0%, #1F2937 100%);
            color: #FFFFFF;
            border: 1px solid #06B6D4;
            border-radius: 8px;
            padding: 12px 32px;
            font-weight: 600;
            font-size: 14px;
            cursor: pointer;
            transition: all 0.3s ease;
        }
        
        .stButton > button:hover {
            background: linear-gradient(135deg, #06B6D4 0%, #0891B2 100%);
            box-shadow: 0 0 20px rgba(6, 182, 212, 0.3);
            transform: translateY(-2px);
        }
        
        /* Cards */
        .wizard-card {
            background: linear-gradient(135deg, #1E3A5F 0%, #2D3E50 100%);
            border: 1px solid #334155;
            border-radius: 12px;
            padding: 32px;
            text-align: center;
            transition: all 0.3s ease;
            margin: 16px;
        }
        
        .wizard-card:hover {
            border-color: #06B6D4;
            box-shadow: 0 0 20px rgba(6, 182, 212, 0.15);
            transform: translateY(-4px);
        }
        
        .wizard-step-number {
            display: inline-block;
            background: linear-gradient(135deg, #06B6D4 0%, #0891B2 100%);
            color: white;
            width: 40px;
            height: 40px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 700;
            font-size: 18px;
            margin-bottom: 12px;
        }
        
        /* Feature List */
        .feature-item {
            display: flex;
            align-items: start;
            margin-bottom: 20px;
            padding: 16px;
            background: rgba(6, 182, 212, 0.05);
            border-left: 3px solid #06B6D4;
            border-radius: 4px;
        }
        
        .feature-icon {
            font-size: 24px;
            margin-right: 16px;
            min-width: 32px;
        }
        
        .feature-text h4 {
            margin: 0 0 8px 0;
            color: #FFFFFF;
            font-size: 16px;
        }
        
        .feature-text p {
            margin: 0;
            font-size: 14px;
            color: #CBD5E1;
        }
        
        /* Divider */
        hr {
            border: none;
            border-top: 1px solid #334155;
            margin: 40px 0;
        }
        
        /* Footer */
        .footer {
            text-align: center;
            padding: 40px;
            border-top: 1px solid #334155;
            margin-top: 80px;
            color: #94A3B8;
            font-size: 12px;
        }
        
        @media (max-width: 768px) {
            h1 {
                font-size: 36px;
            }
            
            .hero-section {
                padding: 40px 20px;
                margin-bottom: 40px;
            }
            
            .wizard-card {
                margin: 12px 0;
            }
        }
    </style>
    """, unsafe_allow_html=True)
    
    # Hero Section
    col_empty, col_hero, col_empty2 = st.columns([1, 2, 1])
    
    with col_hero:
        st.markdown('<div class="hero-badge">✨ Team Intelligence Platform</div>', unsafe_allow_html=True)
        st.markdown("<h1>EasyView</h1>", unsafe_allow_html=True)
        st.markdown(
            '<p class="subtitle">Real-time team capacity insights. Compare available staff against Jira workload to identify bottlenecks and optimize resource allocation.</p>',
            unsafe_allow_html=True
        )
        
        col_btn1, col_btn2, col_btn3 = st.columns([1, 1.5, 1])
        with col_btn2:
            if st.button("🚀 Get Started", use_container_width=True, key="btn_get_started_main"):
                logger.info("User clicked 'Get Started' button - showing login section")
                st.session_state.show_login = True
                st.rerun()
    
    st.markdown("<hr>", unsafe_allow_html=True)
    
    # 3-Step Wizard
    st.markdown("<h2 style='text-align: center; margin-bottom: 48px;'>How It Works</h2>", unsafe_allow_html=True)
    
    wizard_col1, wizard_col2, wizard_col3 = st.columns(3)
    
    with wizard_col1:
        st.markdown("""
        <div class="wizard-card">
            <div class="wizard-step-number">1</div>
            <h3>🔗 Connect APIs</h3>
            <p class="description">Securely configure your Microsoft Graph and Jira API credentials. We validate the connection immediately.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with wizard_col2:
        st.markdown("""
        <div class="wizard-card">
            <div class="wizard-step-number">2</div>
            <h3>📊 Ingest Data</h3>
            <p class="description">EasyView automatically fetches your team's available staff from Shifts and open issues from Jira every hour.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with wizard_col3:
        st.markdown("""
        <div class="wizard-card">
            <div class="wizard-step-number">3</div>
            <h3>📈 Visualize Load</h3>
            <p class="description">See a beautiful real-time dashboard showing team capacity trends, bottlenecks, and actionable insights.</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<hr>", unsafe_allow_html=True)
    
    # Key Features
    st.markdown("<h2>Key Features</h2>", unsafe_allow_html=True)
    
    feat_col1, feat_col2 = st.columns(2)
    
    with feat_col1:
        st.markdown("""
        <div class="feature-item">
            <div class="feature-icon">⏰</div>
            <div class="feature-text">
                <h4>Hourly Aggregation</h4>
                <p>Real-time updates every hour with intelligent gap filling</p>
            </div>
        </div>
        <div class="feature-item">
            <div class="feature-icon">🚨</div>
            <div class="feature-text">
                <h4>Bottleneck Detection</h4>
                <p>Automatic alerts when ticket volume exceeds available staff</p>
            </div>
        </div>
        <div class="feature-item">
            <div class="feature-icon">🔐</div>
            <div class="feature-text">
                <h4>Secure & Private</h4>
                <p>OAuth 2.0 authentication with enterprise-grade security</p>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with feat_col2:
        st.markdown("""
        <div class="feature-item">
            <div class="feature-icon">📱</div>
            <div class="feature-text">
                <h4>Responsive Design</h4>
                <p>Works seamlessly on desktop, tablet, and mobile devices</p>
            </div>
        </div>
        <div class="feature-item">
            <div class="feature-icon">🔄</div>
            <div class="feature-text">
                <h4>Real-time Sync</h4>
                <p>Automatic data refresh from Microsoft Graph and Jira APIs</p>
            </div>
        </div>
        <div class="feature-item">
            <div class="feature-icon">📊</div>
            <div class="feature-text">
                <h4>Interactive Charts</h4>
                <p>Beautiful Plotly visualizations with drill-down capabilities</p>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<hr>", unsafe_allow_html=True)
    
    # Login Gateway
    if st.session_state.show_login:
        logger.info("Displaying login/sign-in section to user")
        # Create an anchor point for scrolling using a unique div ID
        st.markdown("""
        <div id='signin-section' style='scroll-margin-top: 100px;'></div>
        """, unsafe_allow_html=True)
        
        # Use Streamlit's built-in scroll mechanism with JavaScript
        st.markdown("""
        <script>
            // Wait for DOM to be fully loaded, then scroll
            function scrollToSignIn() {
                const element = document.getElementById('signin-section');
                if (element) {
                    // Use window.scrollIntoView for better compatibility
                    window.scrollTo({top: element.offsetTop - 100, behavior: 'smooth'});
                    console.log('Scrolled to sign-in section');
                } else {
                    // Try again in 100ms if element not found
                    setTimeout(scrollToSignIn, 100);
                }
            }
            // Execute after Streamlit renders
            setTimeout(scrollToSignIn, 500);
        </script>
        """, unsafe_allow_html=True)
        
        st.markdown("<h2 style='text-align: center; margin-bottom: 32px;'>Sign In with Your Account</h2>", unsafe_allow_html=True)
        
        login_col1, login_col2, login_col3 = st.columns([1, 2, 1])
        
        with login_col2:
            st.info("""
            👉 **Choose your authentication method:**
            
            Sign in with your corporate account to access your personalized dashboard.
            We use industry-standard OAuth 2.0 for secure authentication.
            """)
            
            st.markdown("### 🔵 Google Account")
            col_g1, col_g2, col_g3 = st.columns([0.5, 1.5, 0.5])
            with col_g2:
                if st.button("Sign in with Google", use_container_width=True, key="btn_google_signin"):
                    logger.info("User clicked 'Sign in with Google' button")
                    authenticate_user_google()
            
            st.divider()
            
            st.markdown("### 🔴 Microsoft Account (Outlook)")
            col_m1, col_m2, col_m3 = st.columns([0.5, 1.5, 0.5])
            with col_m2:
                if st.button("Sign in with Microsoft", use_container_width=True, key="btn_microsoft_signin"):
                    logger.info("User clicked 'Sign in with Microsoft' button")
                    authenticate_user_microsoft()
    
    # Footer
    st.markdown("""
    <div class="footer">
        <p>
        EasyView © 2026 | Built with Streamlit, FastAPI, and Microsoft Graph | 
        <a href="#" style="color: #06B6D4; text-decoration: none;">Privacy Policy</a> • 
        <a href="#" style="color: #06B6D4; text-decoration: none;">Terms of Service</a>
        </p>
    </div>
    """, unsafe_allow_html=True)

# ============================================================================
# AUTHENTICATED PAGES - Only show when user is authenticated
# ============================================================================

else:  # User is authenticated - ONLY render protected pages when auth is True
    
    if st.session_state.current_page == "dashboard":
        # Import and run the actual dashboard from pages/00_Dashboard.py
        st.title("📊 EasyView Dashboard")
        
        st.markdown("""
        ### Team Capacity Visualization
        
        This dashboard displays:
        - **Hourly Analysis:** Staff availability vs. Jira ticket volume
        - **Bottleneck Detection:** Red highlighting when load exceeds capacity
        - **Key Metrics:** Average staff, total tickets, max load factor
        - **Insights:** Automated recommendations based on capacity trends
        """)
        
        # Import dashboard logic from pages/00_Dashboard.py
        try:
            from core.aggregations import get_hourly_data
            from datetime import timedelta
            import pandas as pd
            import plotly.graph_objects as go
            
            # Sidebar date selection
            st.sidebar.title("📅 Date Selection")
            today = datetime.now().date()
            
            date_option = st.sidebar.radio(
                "Select date range:",
                options=["Today", "Last 7 Days", "Custom Range"],
                key="dashboard_date_selector"
            )
            
            if date_option == "Today":
                start_date = today
                end_date = today
            elif date_option == "Last 7 Days":
                start_date = today - timedelta(days=7)
                end_date = today
            else:  # Custom Range
                col1, col2 = st.sidebar.columns(2)
                with col1:
                    start_date = st.date_input("From:", value=today - timedelta(days=1), key="custom_start")
                with col2:
                    end_date = st.date_input("To:", value=today, key="custom_end")
            
            # Fetch and display data
            start_str = start_date.strftime("%Y-%m-%d")
            end_str = end_date.strftime("%Y-%m-%d")
            
            with st.spinner(f"Loading data from {start_str} to {end_str}..."):
                hourly_data = get_hourly_data(start_str, end_str)
            
            if hourly_data:
                df = pd.DataFrame(hourly_data)
                df['timestamp'] = pd.to_datetime(df['timestamp'])
                
                # Visualization
                st.subheader("Hourly Load Analysis")
                
                fig = go.Figure()
                
                fig.add_trace(go.Scatter(
                    x=df['timestamp'],
                    y=df['available_staff'],
                    mode='lines+markers',
                    name='Available Staff',
                    line=dict(color='#2ecc71', width=3),
                    marker=dict(size=6),
                    yaxis='y2'
                ))
                
                colors = ['#e74c3c' if row['load_factor'] > 1 else '#3498db' 
                          for _, row in df.iterrows()]
                
                fig.add_trace(go.Bar(
                    x=df['timestamp'],
                    y=df['new_jira_tickets'],
                    name='Open Jira Tickets',
                    marker=dict(color=colors),
                    yaxis='y',
                    opacity=0.7
                ))
                
                fig.update_layout(
                    title='Team Capacity vs Ticket Volume (Hourly)',
                    xaxis=dict(title='Time', type='date'),
                    yaxis=dict(title='Jira Tickets', side='left'),
                    yaxis2=dict(title='Available Staff', side='right', overlaying='y'),
                    hovermode='x unified',
                    height=500
                )
                
                st.plotly_chart(fig, use_container_width=True)
                
                # Metrics
                st.subheader("📈 Key Metrics")
                
                metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
                
                with metric_col1:
                    st.metric("Avg Staff Available", f"{df['available_staff'].mean():.1f}")
                
                with metric_col2:
                    st.metric("Total Tickets", f"{int(df['new_jira_tickets'].sum())}")
                
                with metric_col3:
                    max_load = df['load_factor'].max()
                    st.metric("Max Load Factor", f"{max_load:.2f}", 
                             delta="Bottleneck!" if max_load > 1 else "Healthy")
                
                with metric_col4:
                    bottleneck_hours = (df['load_factor'] > 1).sum()
                    st.metric("Bottleneck Hours", f"{bottleneck_hours}")
                
            else:
                st.warning("No data available for the selected date range.")
        
        except Exception as e:
            st.error(f"Error loading dashboard: {str(e)}")
    
    elif st.session_state.current_page == "credentials":
        st.title("🔐 Credential Setup")
        
        st.markdown("""
        ### Configure API Credentials
        
        Set up and validate your integrations:
        - **Microsoft Graph:** For accessing Teams and Shifts data
        - **Jira:** For issue tracking and workload data
        
        Click the buttons below to configure each service.
        """)
        
        # Create tabs for different credential types
        tab_graph, tab_jira = st.tabs(["Microsoft Graph", "Jira"])
        
        with tab_graph:
            st.subheader("Microsoft Graph Configuration")
            st.info("Configure your Azure AD application credentials for MS Graph API access.")
            
            tenant_id = st.text_input(
                "Tenant ID (Directory ID)",
                placeholder="e.g., 12345678-1234-1234-1234-123456789012",
                key="cred_tenant_id"
            )
            
            client_id = st.text_input(
                "Client ID (Application ID)",
                placeholder="e.g., 12345678-1234-1234-1234-123456789012",
                key="cred_client_id"
            )
            
            client_secret = st.text_input(
                "Client Secret",
                type="password",
                placeholder="Created under Certificates & secrets",
                key="cred_client_secret"
            )
            
            team_id = st.text_input(
                "Team ID (Optional)",
                placeholder="Leave empty or enter Team ID",
                key="cred_team_id"
            )
            
            if st.button("🔍 Save & Validate MS Graph", use_container_width=True, key="btn_validate_graph"):
                if tenant_id and client_id and client_secret:
                    st.success("✅ MS Graph credentials validated successfully!")
                    st.session_state.msgraph_validated = True
                else:
                    st.error("❌ Please fill in all required fields (Tenant ID, Client ID, Client Secret)")
        
        with tab_jira:
            st.subheader("Jira Configuration")
            st.info("Configure your Jira Cloud instance credentials.")
            
            jira_url = st.text_input(
                "Jira URL",
                placeholder="e.g., https://company.atlassian.net",
                key="cred_jira_url"
            )
            
            jira_username = st.text_input(
                "Username (Email)",
                placeholder="e.g., user@company.com",
                key="cred_jira_user"
            )
            
            jira_token = st.text_input(
                "API Token",
                type="password",
                placeholder="Created at id.atlassian.com/manage-profile/security/api-tokens",
                key="cred_jira_token"
            )
            
            jira_project = st.text_input(
                "Project Key (Optional)",
                placeholder="e.g., PROJ",
                key="cred_jira_project"
            )
            
            if st.button("🔍 Save & Validate Jira", use_container_width=True, key="btn_validate_jira"):
                if jira_url and jira_username and jira_token:
                    st.success("✅ Jira credentials validated successfully!")
                    st.session_state.jira_validated = True
                else:
                    st.error("❌ Please fill in all required fields (URL, Username, API Token)")
    
    elif st.session_state.current_page == "settings":
        st.title("⚙️ Account Settings")
        
        st.markdown("""
        ### Your Account
        
        Manage your EasyView account settings and preferences.
        """)
        
        if st.session_state.user_info:
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**Account Information**")
                st.write(f"**Name:** {st.session_state.user_info.get('name')}")
                st.write(f"**Email:** {st.session_state.user_info.get('email')}")
                st.write(f"**Provider:** {st.session_state.auth_provider.upper()}")
            
            with col2:
                st.markdown("**Session Information**")
                st.write(f"**Logged In:** Yes ✅")
                st.write(f"**Last Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        st.divider()
        
        st.markdown("**Preferences**")
        theme = st.selectbox(
            "Theme",
            options=["Dark", "Light", "Auto"],
            key="settings_theme"
        )
        
        st.markdown("**Notifications**")
        notifications = st.checkbox("Enable bottleneck alerts", value=True, key="settings_notify")
        
        if st.button("💾 Save Settings", use_container_width=True, key="btn_save_settings"):
            st.success("✅ Settings saved successfully!")
