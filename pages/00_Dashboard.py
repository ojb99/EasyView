"""Protected Dashboard - Main hourly capacity visualization (requires authentication)."""

import streamlit as st
import plotly.graph_objects as go
import requests
from datetime import datetime, timedelta
import pandas as pd

# ============================================================================
# AUTHENTICATION CHECK - Only show this page if user is authenticated
# ============================================================================

if "is_authenticated" not in st.session_state or not st.session_state.is_authenticated:
    st.error("❌ **Access Denied**\n\nPlease sign in first to access the Dashboard.")
    st.stop()

st.set_page_config(
    page_title="EasyView Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("📊 EasyView - Hourly Team Capacity Dashboard")

# Check if credentials are set
if not st.session_state.get("jira_validated") and not st.session_state.get("graph_validated"):
    st.warning("""
    ⚠️ **No credentials configured!**
    
    Please go to the **Credential Setup** page first to configure Jira and/or Microsoft Graph.
    """)
    st.stop()


# ============================================================================
# SIDEBAR: Date Range Selection
# ============================================================================

st.sidebar.title("📅 Date Selection")

# Default to today
today = datetime.now().date()

date_option = st.sidebar.radio(
    "Select date range:",
    options=["Today", "Last 7 Days", "Custom Range"]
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
        start_date = st.date_input("From:", value=today - timedelta(days=1))
    with col2:
        end_date = st.date_input("To:", value=today)


# ============================================================================
# FETCH DATA FROM FASTAPI BACKEND
# ============================================================================

@st.cache_data(ttl=300)  # Cache for 5 minutes
def fetch_hourly_data(start: str, end: str):
    """Fetch hourly aggregated data from FastAPI backend."""
    try:
        response = requests.get(
            "http://127.0.0.1:8000/aggregates/hourly",
            params={"start_date": start, "end_date": end},
            timeout=10
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Error fetching data: {str(e)}")
        return []


# Fetch data
start_str = start_date.strftime("%Y-%m-%d")
end_str = end_date.strftime("%Y-%m-%d")

with st.spinner(f"Loading data from {start_str} to {end_str}..."):
    hourly_data = fetch_hourly_data(start_str, end_str)

if not hourly_data:
    st.warning("No data available for the selected date range.")
    st.stop()

# Convert to DataFrame for easier manipulation
df = pd.DataFrame(hourly_data)
df['timestamp'] = pd.to_datetime(df['timestamp'])


# ============================================================================
# MAIN VISUALIZATION: Overlaid Bar + Line Chart
# ============================================================================

st.subheader("Hourly Load Analysis")

# Create figure with secondary y-axis
fig = go.Figure()

# Add staff availability as green line (left axis)
fig.add_trace(go.Scatter(
    x=df['timestamp'],
    y=df['available_staff'],
    mode='lines+markers',
    name='Available Staff',
    line=dict(color='#2ecc71', width=3),
    marker=dict(size=6),
    yaxis='y2'  # Right axis
))

# Add Jira tickets as bars, color-coded by load factor (red if bottleneck)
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

# Update layout with dual y-axes
fig.update_layout(
    title='Team Capacity vs Ticket Volume (Hourly)',
    xaxis=dict(
        title='Time',
        rangeslider=dict(visible=False),
        type='date'
    ),
    yaxis=dict(
        title='Jira Tickets',
        side='left',
        gridcolor='#ecf0f1'
    ),
    yaxis2=dict(
        title='Available Staff',
        side='right',
        overlaying='y'
    ),
    hovermode='x unified',
    plot_bgcolor='#f8f9fa',
    paper_bgcolor='white',
    font=dict(family="Arial, sans-serif", size=12),
    height=500,
    margin=dict(t=100, b=80, l=80, r=80)
)

st.plotly_chart(fig, use_container_width=True)


# ============================================================================
# KEY METRICS
# ============================================================================

st.subheader("📈 Key Metrics")

metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)

with metric_col1:
    avg_staff = df['available_staff'].mean()
    st.metric(
        "Avg Staff Available",
        f"{avg_staff:.1f}",
        delta=None
    )

with metric_col2:
    total_tickets = df['new_jira_tickets'].sum()
    st.metric(
        "Total Tickets",
        f"{int(total_tickets)}",
        delta=None
    )

with metric_col3:
    max_load = df['load_factor'].max()
    st.metric(
        "Max Load Factor",
        f"{max_load:.2f}",
        delta="Bottleneck detected!" if max_load > 1 else "Healthy"
    )

with metric_col4:
    bottleneck_hours = (df['load_factor'] > 1).sum()
    st.metric(
        "Bottleneck Hours",
        f"{bottleneck_hours}",
        delta=f"{(bottleneck_hours/len(df)*100):.0f}% of hours"
    )


# ============================================================================
# DETAILED DATA TABLE
# ============================================================================

st.subheader("📋 Detailed Hourly Breakdown")

# Format dataframe for display
df_display = df.copy()
df_display['timestamp'] = df_display['timestamp'].dt.strftime('%Y-%m-%d %H:%M')
df_display['load_factor'] = df_display['load_factor'].round(2)
df_display['bottleneck'] = df_display['load_factor'].apply(
    lambda x: "🔴 YES" if x > 1 else "🟢 NO"
)

# Rename columns for readability
df_display = df_display.rename(columns={
    'timestamp': 'Time',
    'available_staff': 'Staff',
    'new_jira_tickets': 'Tickets',
    'load_factor': 'Load',
    'bottleneck': 'Bottleneck?'
})

st.dataframe(
    df_display[['Time', 'hour', 'Staff', 'Tickets', 'Load', 'Bottleneck?']],
    use_container_width=True,
    height=400
)


# ============================================================================
# INSIGHTS & RECOMMENDATIONS
# ============================================================================

st.subheader("💡 Insights & Recommendations")

insights = []

bottleneck_hours_list = df[df['load_factor'] > 1]['timestamp'].dt.strftime('%H:%M').tolist()
if bottleneck_hours_list:
    insights.append(
        f"⚠️ **Bottleneck hours detected:** {', '.join(bottleneck_hours_list[:5])} "
        f"{'and more...' if len(bottleneck_hours_list) > 5 else ''}. "
        f"Consider adding staff or prioritizing issues."
    )

avg_load = df['load_factor'].mean()
if avg_load > 1:
    insights.append(
        f"📊 **High average load factor ({avg_load:.2f}):** Team is consistently under pressure. "
        f"Consider capacity planning or resource allocation."
    )
else:
    insights.append(
        f"✅ **Good capacity ratio ({avg_load:.2f}):** Team has reasonable headroom for incoming tickets."
    )

if max_staff := df['available_staff'].max():
    min_staff = df['available_staff'].min()
    if min_staff < max_staff * 0.5:
        insights.append(
            f"👥 **Staff variance detected:** Available staff ranges from {min_staff} to {max_staff}. "
            f"Consider shift planning."
        )

if not insights:
    insights.append("✅ All metrics look healthy!")

for insight in insights:
    st.info(insight)


# ============================================================================
# DEBUG INFO (Hidden by default)
# ============================================================================

with st.expander("🔧 Debug Information"):
    st.write(f"**Date Range:** {start_str} to {end_str}")
    st.write(f"**Records Fetched:** {len(hourly_data)}")
    st.json({
        "start_date": start_str,
        "end_date": end_str,
        "sample_record": hourly_data[0] if hourly_data else None
    })
