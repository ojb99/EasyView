"""
EasyView Landing Page - LEGACY FILE
⚠️ DEPRECATION NOTICE: This file is deprecated. Use 'streamlit run app.py' instead.
Landing page functionality has been integrated into app.py.
"""

import streamlit as st

# Display deprecation message and redirect
st.error("""
⚠️ **DEPRECATED - Please Use app.py Instead**

This standalone dashboard.py file is deprecated. Please run:
```bash
streamlit run app.py
```

All landing page and authentication features are now integrated into the main app.py file.
This file will be removed in a future update.
""")

st.stop()

# ============================================================================
# LEGACY CODE BELOW - NOT USED
# ============================================================================

# ============================================================================
# CUSTOM CSS FOR ENTERPRISE DARK THEME
# ============================================================================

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
    
    .primary-button {
        background: linear-gradient(135deg, #06B6D4 0%, #0891B2 100%);
        border: none;
        padding: 14px 40px;
        font-size: 16px;
        font-weight: 700;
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
    
    .wizard-icon {
        font-size: 48px;
        margin-bottom: 16px;
        display: block;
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
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: rgba(51, 65, 85, 0.3);
        border-radius: 8px;
        padding: 8px;
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 6px;
        padding: 8px 16px;
        color: #94A3B8;
        background: transparent;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #1E40AF 0%, #0891B2 100%);
        color: #FFFFFF;
    }
    
    /* Divider */
    hr {
        border: none;
        border-top: 1px solid #334155;
        margin: 40px 0;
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
    
    /* Footer */
    .footer {
        text-align: center;
        padding: 40px;
        border-top: 1px solid #334155;
        margin-top: 80px;
        color: #94A3B8;
        font-size: 12px;
    }
    
    /* Responsive */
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

# ============================================================================
# SESSION STATE MANAGEMENT
# ============================================================================

if "show_login" not in st.session_state:
    st.session_state.show_login = False

# ============================================================================
# HERO SECTION
# ============================================================================

col_empty, col_hero, col_empty2 = st.columns([1, 2, 1])

with col_hero:
    st.markdown('<div class="hero-badge">✨ Team Intelligence Platform</div>', unsafe_allow_html=True)
    
    st.markdown("""
    <h1>EasyView</h1>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <p class="subtitle">
    Real-time team capacity insights. Compare available staff against Jira workload 
    to identify bottlenecks and optimize resource allocation.
    </p>
    """, unsafe_allow_html=True)
    
    # Get Started Button
    col_btn1, col_btn2, col_btn3 = st.columns([1, 1.5, 1])
    with col_btn2:
        if st.button("🚀 Get Started", use_container_width=True, key="btn_get_started"):
            st.session_state.show_login = True
            st.rerun()

st.markdown("<hr>", unsafe_allow_html=True)

# ============================================================================
# 3-STEP WIZARD (HOW IT WORKS)
# ============================================================================

st.markdown("<h2 style='text-align: center; margin-bottom: 48px;'>How It Works</h2>", unsafe_allow_html=True)

# Create three columns for wizard steps
wizard_col1, wizard_col2, wizard_col3 = st.columns(3)

with wizard_col1:
    st.markdown("""
    <div class="wizard-card">
        <div class="wizard-step-number">1</div>
        <h3>🔗 Connect APIs</h3>
        <p class="description">
        Securely configure your Microsoft Graph and Jira API credentials. 
        We validate the connection immediately.
        </p>
    </div>
    """, unsafe_allow_html=True)

with wizard_col2:
    st.markdown("""
    <div class="wizard-card">
        <div class="wizard-step-number">2</div>
        <h3>📊 Ingest Data</h3>
        <p class="description">
        EasyView automatically fetches your team's available staff from Shifts 
        and open issues from Jira every hour.
        </p>
    </div>
    """, unsafe_allow_html=True)

with wizard_col3:
    st.markdown("""
    <div class="wizard-card">
        <div class="wizard-step-number">3</div>
        <h3>📈 Visualize Load</h3>
        <p class="description">
        See a beautiful real-time dashboard showing team capacity trends, 
        bottlenecks, and actionable insights.
        </p>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<hr>", unsafe_allow_html=True)

# ============================================================================
# KEY FEATURES SECTION
# ============================================================================

st.markdown("<h2>Key Features</h2>", unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    st.markdown("""
    <div class="feature-item">
        <div class="feature-icon">⏰</div>
        <div class="feature-text">
            <h4>Hourly Aggregation</h4>
            <p>Real-time updates every hour with intelligent gap filling</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="feature-item">
        <div class="feature-icon">🚨</div>
        <div class="feature-text">
            <h4>Bottleneck Detection</h4>
            <p>Automatic alerts when ticket volume exceeds available staff</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="feature-item">
        <div class="feature-icon">🔐</div>
        <div class="feature-text">
            <h4>Secure & Private</h4>
            <p>OAuth 2.0 authentication with enterprise-grade security</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="feature-item">
        <div class="feature-icon">📱</div>
        <div class="feature-text">
            <h4>Responsive Design</h4>
            <p>Works seamlessly on desktop, tablet, and mobile devices</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="feature-item">
        <div class="feature-icon">🔄</div>
        <div class="feature-text">
            <h4>Real-time Sync</h4>
            <p>Automatic data refresh from Microsoft Graph and Jira APIs</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="feature-item">
        <div class="feature-icon">📊</div>
        <div class="feature-text">
            <h4>Interactive Charts</h4>
            <p>Beautiful Plotly visualizations with drill-down capabilities</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<hr>", unsafe_allow_html=True)

# ============================================================================
# LOGIN GATEWAY SECTION
# ============================================================================

if st.session_state.show_login:
    st.markdown("<h2 style='text-align: center; margin-bottom: 32px;'>Sign In with Your Account</h2>", unsafe_allow_html=True)
    
    # Sign-in options
    login_col1, login_col2, login_col3 = st.columns([1, 2, 1])
    
    with login_col2:
        st.info("""
        👉 **Choose your authentication method:**
        
        Sign in with your corporate account to access your personalized dashboard.
        We use industry-standard OAuth 2.0 for secure authentication.
        """)
        
        # Google Sign-in
        st.markdown("### Google Account")
        if st.button("🔵 Sign in with Google", use_container_width=True, key="btn_google"):
            st.info("🔄 Redirecting to Google Sign-in...\n\n*(In production, this will open Google OAuth flow)*")
            st.session_state.show_login = False
        
        st.divider()
        
        # Microsoft Sign-in
        st.markdown("### Microsoft Account (Outlook)")
        if st.button("🔴 Sign in with Microsoft", use_container_width=True, key="btn_microsoft"):
            st.info("🔄 Redirecting to Microsoft Sign-in...\n\n*(In production, this will open Microsoft Entra ID OAuth flow)*")
            st.session_state.show_login = False

# ============================================================================
# FOOTER
# ============================================================================

st.markdown("""
<div class="footer">
    <p>
    EasyView © 2026 | Built with Streamlit, FastAPI, and Microsoft Graph | 
    <a href="#" style="color: #06B6D4; text-decoration: none;">Privacy Policy</a> • 
    <a href="#" style="color: #06B6D4; text-decoration: none;">Terms of Service</a>
    </p>
</div>
""", unsafe_allow_html=True)
