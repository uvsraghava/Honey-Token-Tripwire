import streamlit as st
import pandas as pd
import os
import plotly.graph_objects as go
import time

# --- PAGE CONFIGURATION (Force Dark Mode & Wide Layout) ---
st.set_page_config(page_title="SOC Alpha", layout="wide", initial_sidebar_state="collapsed")

# --- CUSTOM CSS ANIMATIONS & STYLING ---
# We inject raw CSS to create glowing text, neon borders, and the flashing breach animation
st.markdown("""
    <style>
    /* Dark Cyberpunk Theme */
    .stApp { background-color: #0e1117; color: #00ffcc; font-family: 'Courier New', Courier, monospace; }
    
    /* Neon glowing boxes for metrics */
    div[data-testid="metric-container"] {
        background-color: #1a1e24;
        border: 1px solid #00ffcc;
        border-radius: 5px;
        padding: 15px;
        box-shadow: 0 0 10px #00ffcc22;
    }
    
    /* Flashing Animation for Critical Breaches */
    @keyframes siren {
        0% { box-shadow: 0 0 10px red; border-color: red; background-color: #330000; }
        50% { box-shadow: 0 0 40px red; border-color: #ff4b4b; background-color: #550000; }
        100% { box-shadow: 0 0 10px red; border-color: red; background-color: #330000; }
    }
    .breach-alert {
        animation: siren 1s infinite;
        padding: 20px;
        color: white;
        text-align: center;
        border-radius: 10px;
        border: 3px solid red;
        font-size: 24px;
        font-weight: bold;
        margin-bottom: 20px;
    }
    
    /* Glowing Title */
    .title-glow { text-shadow: 0 0 10px #00ffcc; color: #00ffcc; text-align: center; padding-bottom: 20px; }
    </style>
""", unsafe_allow_html=True)

st.markdown("<h1 class='title-glow'>🛡️ ALPHA-SEC: EXECUTIVE THREAT TERMINAL</h1>", unsafe_allow_html=True)

LOG_FILE = "database_audit.log"

def load_and_parse_logs():
    if not os.path.exists(LOG_FILE):
        return []
    
    parsed_data = []
    with open(LOG_FILE, "r") as f:
        for line in f.readlines():
            try:
                timestamp = line.split("]")[0].strip("[")
                ip = line.split("IP: ")[1].split(" | ")[0]
                query = line.split("QUERY: ")[1].strip()
                status = "🚨 CRITICAL BREACH" if "admin@scit.edu.in" in query else "✅ SAFE"
                parsed_data.append({"Timestamp": timestamp, "Status": status, "Source IP": ip, "Query": query})
            except:
                continue
    return parsed_data

# --- DATA PROCESSING ---
parsed_logs = load_and_parse_logs()

if parsed_logs:
    df = pd.DataFrame(parsed_logs)
    total_queries = len(df)
    total_breaches = len(df[df["Status"] == "🚨 CRITICAL BREACH"])
    
    # --- ANIMATED BREACH BANNER ---
    # If there is a breach, show the flashing CSS animation
    if total_breaches > 0:
        st.markdown(f"<div class='breach-alert'>⚠️ ACTION REQUIRED: {total_breaches} HONEYTOKEN BREACHES DETECTED ⚠️</div>", unsafe_allow_html=True)

    # --- TOP METRICS ---
    col1, col2, col3 = st.columns(3)
    col1.metric("NETWORK VOLUME", f"{total_queries} Queries")
    col2.metric("THREAT INTEL", f"{len(df['Source IP'].unique())} Unique IPs")
    col3.metric("BLOCKED ASSETS", total_breaches, delta="-Threat Neutralized", delta_color="inverse")
    
    st.markdown("<hr style='border-color: #00ffcc44;'>", unsafe_allow_html=True)
    
    # --- ANIMATED PLOTLY GAUGE CHART ---
    # This creates a speedometer that visually shows the threat density
    threat_ratio = (total_breaches / total_queries) * 100 if total_queries > 0 else 0
    
    fig = go.Figure(go.Indicator(
        mode = "gauge+number",
        value = threat_ratio,
        title = {'text': "NETWORK THREAT DENSITY (%)", 'font': {'color': '#00ffcc', 'size': 20}},
        number = {'font': {'color': '#00ffcc'}},
        gauge = {
            'axis': {'range': [None, 100], 'tickcolor': "#00ffcc"},
            'bar': {'color': "#ff4b4b" if threat_ratio > 0 else "#00ffcc"},
            'bgcolor': "black",
            'borderwidth': 2,
            'bordercolor': "#00ffcc",
            'steps': [
                {'range': [0, 5], 'color': '#1a1e24'},
                {'range': [5, 100], 'color': '#330000'}],
        }
    ))
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", font={'color': "#00ffcc"}, height=350)
    
    # Layout the Chart and the Data Table side-by-side
    chart_col, table_col = st.columns([1, 2])
    
    with chart_col:
        st.plotly_chart(fig, use_container_width=True)
        
    with table_col:
        st.markdown("### 📡 LIVE INTERCEPT LOG")
        def style_rows(row):
            if row['Status'] == '🚨 CRITICAL BREACH':
                return ['background-color: #550000; color: #ff4b4b'] * len(row)
            return [''] * len(row)
        
        # Display the styled table (shows latest events at the top)
        st.dataframe(
            df.iloc[::-1].style.apply(style_rows, axis=1), 
            use_container_width=True, 
            height=350,
            hide_index=True
        )

else:
    st.info("System Online. Waiting for network traffic...")