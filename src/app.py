import os
import sqlite3
import pandas as pd
import streamlit as st
import plotly.express as px

# ---------------------------------------------------------
# PAGE CONFIGURATION & THEME
# ---------------------------------------------------------
st.set_page_config(
    page_title="Finance Analytics Dashboard",
    page_icon="💳",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom premium CSS styling to enable sidebar buttons and header overrides
st.markdown(
    """
    <style>
        /* Base page styling */
        .stApp {
            background-color: #FAFBFD;
            color: #0F172A;
        }
        body, button, input, select, textarea {
            font-family: 'Inter', sans-serif !important;
        }
        
        /* Hide default header */
        header[data-testid="stHeader"] {
            display: none !important;
            visibility: hidden !important;
            height: 0px !important;
        }
        
        /* Style Sidebar */
        section[data-testid="stSidebar"] {
            background-color: #F8F9FD !important;
            border-right: 1px solid #E2E8F0;
        }
        
        /* Streamlit structural padding */
        .block-container {
            padding-top: 1.5rem !important;
            padding-bottom: 1.5rem !important;
            padding-left: 2.5rem !important;
            padding-right: 2.5rem !important;
        }
        
        /* Transform st.radio into an active Sidebar Menu */
        div[data-testid="stSidebarNav"] {
            display: none !important;
        }
        div[data-testid="stRadio"] > label {
            display: none !important;
        }
        div[data-testid="stRadio"] {
            padding: 0 !important;
            margin: 0 !important;
        }
        /* Hide default Streamlit radio buttons/dots */
        div[data-testid="stRadio"] input[type="radio"] {
            display: none !important;
        }
        div[data-testid="stRadio"] div[role="radiogroup"] > label > div:first-child {
            display: none !important;
            width: 0px !important;
            height: 0px !important;
        }
        div[data-testid="stRadio"] label [data-testid="stRadioButton"] {
            display: none !important;
        }
        div[data-testid="stRadio"] label svg {
            display: none !important;
        }
        /* Style the item containers */
        div[data-testid="stRadio"] div[role="radiogroup"] {
            flex-direction: column !important;
            gap: 6px !important;
        }
        div[data-testid="stRadio"] div[role="radiogroup"] > label {
            display: flex !important;
            align-items: center !important;
            background-color: transparent !important;
            border-radius: 8px !important;
            padding: 12px 16px !important;
            margin: 0px !important;
            width: 100% !important;
            cursor: pointer !important;
            border: 1px solid transparent !important;
            transition: all 0.15s ease !important;
        }
        /* Hover states */
        div[data-testid="stRadio"] div[role="radiogroup"] > label:hover {
            background-color: #F1F5F9 !important;
        }
        /* Selected states */
        div[data-testid="stRadio"] div[role="radiogroup"] > label[data-checked="true"] {
            background-color: #EEF2FF !important;
            border: 1px solid #C7D2FE !important;
        }
        /* Style text/emoji container */
        div[data-testid="stRadio"] div[role="radiogroup"] label [data-testid="stMarkdownContainer"] {
            display: flex !important;
            align-items: center !important;
            gap: 12px !important;
            width: 100% !important;
            color: #475569 !important; /* Dark Slate */
            font-size: 15px !important;
            font-weight: 600 !important;
        }
        div[data-testid="stRadio"] div[role="radiogroup"] label[data-checked="true"] [data-testid="stMarkdownContainer"] {
            color: #4F46E5 !important; /* Active Indigo */
            font-weight: 700 !important;
        }
        /* Force child elements to inherit styles to prevent white/faint color */
        div[data-testid="stRadio"] div[role="radiogroup"] label * {
            color: inherit !important;
            font-size: 15px !important;
            font-weight: inherit !important;
            font-family: 'Inter', sans-serif !important;
        }
        div[data-testid="stRadio"] div[role="radiogroup"] label[data-checked="true"] * {
            color: #4F46E5 !important;
            font-weight: 700 !important;
        }
        div[data-testid="stRadio"] div[role="radiogroup"] label[data-checked="false"] * {
            color: #475569 !important;
            font-weight: 600 !important;
        }
        
        /* Premium Custom Table Styles */
        .custom-table-container {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 12px;
            padding: 20px;
            box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.05);
            margin-bottom: 12px;
        }
        .table-header-row {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 12px;
        }
        .table-title {
            margin: 0;
            font-size: 18px;
            font-weight: 800;
            color: #0F172A;
        }
        .custom-table {
            width: 100%;
            border-collapse: collapse;
            text-align: left;
        }
        .custom-table th {
            background-color: #F8FAFC;
            color: #64748B;
            font-size: 11px;
            font-weight: 700;
            text-transform: uppercase;
            padding: 10px 14px;
            border-bottom: 1px solid #E2E8F0;
        }
        .custom-table td {
            padding: 12px 14px;
            font-size: 13px;
            color: #334155;
            border-bottom: 1px solid #F1F5F9;
        }
        
        /* Custom Button Styling */
        div.stButton > button {
            background-color: #F1F5F9 !important;
            color: #475569 !important;
            padding: 6px 14px !important;
            border-radius: 6px !important;
            font-size: 13px !important;
            font-weight: 700 !important;
            border: 1px solid #E2E8F0 !important;
            height: auto !important;
            line-height: 1.2 !important;
        }
        div.stButton > button:hover {
            background-color: #E2E8F0 !important;
            color: #0F172A !important;
            border-color: #CBD5E1 !important;
        }
        
        /* Functional Download Button Custom CSS */
        div.stDownloadButton {
            margin-top: 4px !important;
        }
        div.stDownloadButton > button {
            background-color: #6366F1 !important;
            color: #FFFFFF !important;
            border-radius: 8px !important;
            padding: 10px 20px !important;
            font-size: 14px !important;
            font-weight: 700 !important;
            border: none !important;
            box-shadow: 0 4px 6px -1px rgba(99, 102, 241, 0.15) !important;
            transition: all 0.2s !important;
        }
        div.stDownloadButton > button:hover {
            background-color: #4F46E5 !important;
            color: #FFFFFF !important;
            box-shadow: 0 4px 12px rgba(79, 70, 229, 0.3) !important;
        }
        
        /* Badges */
        .badge-paid {
            background-color: #DCFCE7;
            color: #15803D;
            padding: 4px 10px;
            border-radius: 9999px;
            font-size: 10px;
            font-weight: 700;
        }
        .badge-overdue {
            background-color: #FEE2E2;
            color: #B91C1C;
            padding: 4px 10px;
            border-radius: 9999px;
            font-size: 10px;
            font-weight: 700;
        }
        .badge-disputed {
            background-color: #FEF3C7;
            color: #D97706;
            padding: 4px 10px;
            border-radius: 9999px;
            font-size: 10px;
            font-weight: 700;
        }
        .badge-risk-high {
            background-color: #FEE2E2;
            color: #B91C1C;
            padding: 4px 10px;
            border-radius: 6px;
            font-size: 10px;
            font-weight: 700;
        }
        .link-id {
            color: #4F46E5;
            font-weight: 700;
            text-decoration: none;
        }
    </style>
    """,
    unsafe_allow_html=True
)

# Helper functions for card layouts
def render_kpi_card(label, value, trend_value, trend_direction, icon_char, icon_bg_color, icon_text_color):
    trend_color = "#10B981" if trend_direction == "up" else "#EF4444"
    trend_arrow = "▲" if trend_direction == "up" else "▼"
    st.markdown(
        f"""
        <div style="
            background-color: #FFFFFF !important;
            border: 1px solid #E2E8F0 !important;
            padding: 10px 12px !important;
            border-radius: 12px !important;
            box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.05) !important;
            display: flex !important;
            flex-direction: row !important;
            justify-content: space-between !important;
            align-items: center !important;
            height: 95px !important;
            min-width: 0 !important;
            overflow: hidden !important;
            margin-bottom: 8px !important;
        ">
            <div style="min-width: 0 !important; flex: 1 !important; display: flex !important; flex-direction: column !important; justify-content: center !important;">
                <p style="margin: 0 !important; font-size: 10px !important; font-weight: 700 !important; color: #64748B !important; text-transform: uppercase !important; letter-spacing: 0.5px !important; white-space: nowrap !important; overflow: hidden !important; text-overflow: ellipsis !important;">{label}</p>
                <h3 style="margin: 2px 0 !important; font-size: 18px !important; font-weight: 800 !important; color: #0F172A !important; letter-spacing: -0.5px !important; white-space: nowrap !important; overflow: hidden !important; text-overflow: ellipsis !important; line-height: 1.2 !important;" title="{value}">{value}</h3>
                <div style="margin: 0 !important; font-size: 9px !important; font-weight: 700 !important; color: {trend_color} !important; display: flex !important; flex-direction: row !important; align-items: center !important; gap: 3px !important; white-space: nowrap !important;">
                    <span style="color: {trend_color} !important;">{trend_arrow}</span> {trend_value} <span style="color: #94A3B8 !important; font-weight: 500 !important;">vs last week</span>
                </div>
            </div>
            <div style="
                width: 32px !important; 
                height: 32px !important; 
                border-radius: 50% !important; 
                background-color: {icon_bg_color} !important; 
                color: {icon_text_color} !important; 
                display: flex !important; 
                align-items: center !important; 
                justify-content: center !important; 
                font-size: 14px !important;
                flex-shrink: 0 !important;
                margin-left: 6px !important;
            ">
                {icon_char}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

def render_bottom_status_card(icon, label, value, status_text, status_color="#10B981"):
    st.markdown(
        f"""
        <div style="
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            padding: 12px 14px;
            border-radius: 12px;
            box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.05);
            display: flex;
            align-items: center;
            gap: 12px;
            height: 80px;
        ">
            <div style="
                width: 36px;
                height: 36px;
                border-radius: 50%;
                background-color: #F8FAFC;
                border: 1px solid #E2E8F0;
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 16px;
                flex-shrink: 0;
            ">
                {icon}
            </div>
            <div style="min-width: 0; flex: 1;">
                <p style="margin: 0; font-size: 9px; color: #64748B; font-weight: 700; text-transform: uppercase; letter-spacing: 0.5px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">{label}</p>
                <h4 style="margin: 1px 0; font-size: 14px; font-weight: 800; color: #0F172A; line-height: 1.1; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;" title="{value}">{value}</h4>
                <p style="margin: 0; font-size: 10px; color: {status_color}; font-weight: 700; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">{status_text}</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

# ---------------------------------------------------------
# DATA ACCESS LAYERS & CALCULATIONS
# ---------------------------------------------------------
DB_FILE = "financial_ops.db"

@st.cache_data
def get_clean_csv():
    if not os.path.exists(DB_FILE):
        return b""
    conn = sqlite3.connect(DB_FILE)
    df = pd.read_sql_query("SELECT * FROM view_financial_ops_joined;", conn)
    conn.close()
    return df.to_csv(index=False).encode('utf-8')

@st.cache_data
def load_db_data():
    if not os.path.exists(DB_FILE):
        # Auto-run data generation and ETL pipeline if DB is missing (useful for Streamlit Cloud deployment)
        try:
            import subprocess
            import sys
            # Generate raw mock data if missing
            if not os.path.exists("data/invoices.csv") or not os.path.exists("data/transactions.csv"):
                os.makedirs("data", exist_ok=True)
                subprocess.run([sys.executable, "src/generate_data.py"], check=True)
            # Run ETL pipeline to build SQLite database
            subprocess.run([sys.executable, "src/etl_pipeline.py"], check=True)
        except Exception as e:
            st.error(f"Failed to auto-initialize database: {e}")
            return None
            
    if not os.path.exists(DB_FILE):
        return None
    
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # KPIs
    total_rev = cursor.execute("SELECT SUM(amount) FROM invoices;").fetchone()[0] or 0.0
    total_invs = cursor.execute("SELECT COUNT(*) FROM invoices;").fetchone()[0] or 0
    total_txns = cursor.execute("SELECT COUNT(*) FROM transactions;").fetchone()[0] or 0
    total_net = cursor.execute("SELECT SUM(net_revenue) FROM transactions;").fetchone()[0] or 0.0
    total_high_risk = cursor.execute("SELECT COUNT(*) FROM transactions WHERE risk_score >= 0.75;").fetchone()[0] or 0
    
    # Daily trend line (last 10 days)
    df_trend = pd.read_sql_query(
        "SELECT issue_date, SUM(amount) AS daily_amount FROM invoices GROUP BY issue_date ORDER BY issue_date DESC LIMIT 10;",
        conn
    )
    df_trend = df_trend.iloc[::-1].reset_index(drop=True)
    df_trend['formatted_date'] = pd.to_datetime(df_trend['issue_date']).dt.strftime('%b %d')
    
    # Top vendors donut
    df_vendor = pd.read_sql_query(
        "SELECT vendor_name, SUM(net_revenue) AS revenue FROM view_financial_ops_joined GROUP BY vendor_name ORDER BY revenue DESC;",
        conn
    )
    
    # Recent Invoices
    df_recent = pd.read_sql_query(
        "SELECT invoice_id, vendor_name, issue_date, due_date, amount, payment_status FROM invoices ORDER BY issue_date DESC, invoice_id DESC LIMIT 5;",
        conn
    )
    
    # High Risk Transactions
    df_risk = pd.read_sql_query(
        "SELECT transaction_id, invoice_id, vendor_name, amount, risk_score, issue_date FROM view_financial_ops_joined WHERE payment_status IN ('Disputed', 'Overdue') AND risk_score IS NOT NULL ORDER BY risk_score DESC LIMIT 5;",
        conn
    )
    
    conn.close()
    
    return {
        "total_revenue": total_rev,
        "total_invoices": total_invs,
        "total_transactions": total_txns,
        "total_net_revenue": total_net,
        "high_risk_count": total_high_risk,
        "df_trend": df_trend,
        "df_vendor": df_vendor,
        "df_recent": df_recent,
        "df_risk": df_risk
    }

# ---------------------------------------------------------
# INTERACTIVE NAVIGATION SETUP (SESSION STATE)
# ---------------------------------------------------------
# Page Index mappings: 0=Overview, 1=Invoices, 2=Transactions, 3=Vendors, 4=Risk Monitor
if 'page_index' not in st.session_state:
    st.session_state.page_index = 0

# ---------------------------------------------------------
# SIDEBAR CONTENT
# ---------------------------------------------------------
with st.sidebar:
    st.markdown(
        """
        <div style="padding-bottom: 8px;">
            <div style="font-size: 42px; margin-bottom: 4px;">💳</div>
            <h3 style="margin: 0; font-size: 20px; color: #0F172A; font-weight: 800; line-height: 1.2;">Finance Analytics</h3>
            <p style="margin: 2px 0 0 0; font-size: 13px; color: #64748B; font-weight: 600;">Operations Platform</p>
        </div>
        <div style="height: 1px; background-color: #E2E8F0; margin: 8px 0 16px 0;"></div>
        """,
        unsafe_allow_html=True
    )
    
    # Streamlit Radio styled using CSS to look like custom nav items
    selected_page_label = st.radio(
        "Navigation",
        options=["🏠 Overview", "📄 Invoices", "🔄 Transactions", "👥 Vendors", "🛡️ Risk Monitor"],
        index=st.session_state.page_index,
        label_visibility="collapsed",
        key="nav_radio"
    )
    
    # Sync radio click back to state index
    page_labels = ["🏠 Overview", "📄 Invoices", "🔄 Transactions", "👥 Vendors", "🛡️ Risk Monitor"]
    st.session_state.page_index = page_labels.index(selected_page_label)
    
    st.markdown(
        """
        <div style="display: flex; align-items: center; gap: 12px; margin-top: 24px; padding: 4px;">
            <div style="width: 40px; height: 40px; border-radius: 50%; background-color: #EEF2FF; color: #4F46E5; display: flex; align-items: center; justify-content: center; font-weight: 700; font-size: 14px; flex-shrink: 0;">FC</div>
            <div style="min-width: 0; flex: 1;">
                <p style="margin: 0; font-size: 13px; font-weight: 700; color: #0F172A; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">Finance Controller</p>
                <p style="margin: 0; font-size: 10px; color: #64748B; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">Admin</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

# ---------------------------------------------------------
# MAIN APP ROUTING & DISPLAY
# ---------------------------------------------------------
data = load_db_data()

if data is None:
    st.title("💸 Financial Operations & Risk Platform")
    st.warning("⚠️ Database 'financial_ops.db' not found. Please run the ETL Pipeline first!")
else:
    # ---------------------------------------------------------
    # ROUTE: OVERVIEW PAGE (0)
    # ---------------------------------------------------------
    if st.session_state.page_index == 0:
        # Header
        col_title, col_actions = st.columns([3, 2])
        with col_title:
            st.markdown(
                """
                <h1 style="margin: 0; font-size: 32px; color: #0F172A; font-weight: 800; letter-spacing: -0.5px;">Finance Analytics Dashboard</h1>
                <p style="margin: 0; font-size: 14px; color: #64748B; font-weight: 500;">Corporate Invoice & Transaction Intelligence</p>
                """,
                unsafe_allow_html=True
            )
        with col_actions:
            # Layout alignment for date selector and FUNCTIONAL Download button
            d_col1, d_col2 = st.columns([1, 1])
            with d_col1:
                st.markdown(
                    """
                    <div style="background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 8px; padding: 8px 12px; font-size: 13px; font-weight: 600; color: #334155; cursor: pointer; text-align: center; box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05); margin-top:4px;">
                        📅 May 18 – May 25, 2025
                    </div>
                    """,
                    unsafe_allow_html=True
                )
            with d_col2:
                # Actual active download button matching layout CSS
                st.download_button(
                    label="📥 Download Report",
                    data=get_clean_csv(),
                    file_name="financial_operations_report.csv",
                    mime="text/csv",
                    key="dl_report_btn"
                )

        st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

        # KPI Row
        kpi_cols = st.columns(5)
        with kpi_cols[0]:
            render_kpi_card("Total Revenue", f"${data['total_revenue']:,.0f}", "12.5%", "up", "💵", "#DCFCE7", "#15803D")
        with kpi_cols[1]:
            render_kpi_card("Total Invoices", f"{data['total_invoices']:,}", "8.3%", "up", "📄", "#E0F2FE", "#0369A1")
        with kpi_cols[2]:
            render_kpi_card("Total Transactions", f"{data['total_transactions']:,}", "7.6%", "up", "🔄", "#F3E8FF", "#7E22CE")
        with kpi_cols[3]:
            render_kpi_card("Net Revenue", f"${data['total_net_revenue']:,.0f}", "11.2%", "up", "📈", "#FFEDD5", "#C2410C")
        with kpi_cols[4]:
            render_kpi_card("High Risk Transactions", f"{data['high_risk_count']}", "-15.0%", "down", "🛡️", "#FEE2E2", "#B91C1C")

        # Charts Row
        chart_col1, chart_col2 = st.columns([3, 2])
        with chart_col1:
            st.markdown(
                """
                <div style="background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 12px; padding: 20px; box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.05); margin-bottom: 12px; height: 360px;">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                        <h3 style="margin: 0; font-size: 18px; font-weight: 800; color: #0F172A;">Revenue Overview</h3>
                        <div style="background-color: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 6px; padding: 4px 8px; font-size: 11px; font-weight: 600; color: #475569; cursor: pointer;">Daily ▼</div>
                    </div>
                """,
                unsafe_allow_html=True
            )
            fig_line = px.line(data["df_trend"], x="formatted_date", y="daily_amount", markers=True)
            fig_line.update_traces(
                line=dict(color="#6366F1", width=3),
                marker=dict(size=8, color="#6366F1", symbol="circle"),
                fill='tozeroy',
                fillcolor='rgba(99, 102, 241, 0.04)'
            )
            fig_line.update_layout(
                margin=dict(t=5, b=5, l=5, r=5),
                height=280,
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
                xaxis=dict(showgrid=True, gridcolor="#F1F5F9", tickfont=dict(size=11, color="#64748B"), title=None),
                yaxis=dict(showgrid=True, gridcolor="#F1F5F9", tickfont=dict(size=11, color="#64748B"), title=None)
            )
            st.plotly_chart(fig_line, use_container_width=True, config={"displayModeBar": False})
            st.markdown("</div>", unsafe_allow_html=True)

        with chart_col2:
            st.markdown(
                """
                <div style="background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 12px; padding: 20px; box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.05); margin-bottom: 12px; height: 360px;">
                    <h3 style="margin: 0 0 8px 0; font-size: 18px; font-weight: 800; color: #0F172A;">Revenue by Vendor (Top 5)</h3>
                """,
                unsafe_allow_html=True
            )
            df_v = data["df_vendor"]
            top_4 = df_v.head(4).copy()
            others_val = df_v.iloc[4:]["revenue"].sum()
            others_df = pd.DataFrame([{"vendor_name": "Others", "revenue": others_val}])
            df_pie = pd.concat([top_4, others_df], ignore_index=True)
            total_p = df_pie["revenue"].sum()
            
            df_pie['legend_label'] = df_pie.apply(
                lambda r: f"{r['vendor_name']} &nbsp;&nbsp; <b>${r['revenue']:,.0f}</b> <span style='color:#94A3B8;'>({r['revenue']/total_p*100:.1f}%)</span>",
                axis=1
            )
            fig_pie = px.pie(
                df_pie, values="revenue", names="legend_label", color="vendor_name",
                color_discrete_map={
                    df_pie.iloc[0]["vendor_name"]: "#6366F1",
                    df_pie.iloc[1]["vendor_name"]: "#3B82F6",
                    df_pie.iloc[2]["vendor_name"]: "#10B981",
                    df_pie.iloc[3]["vendor_name"]: "#F59E0B",
                    "Others": "#94A3B8"
                },
                hole=0.62
            )
            fig_pie.update_layout(
                margin=dict(t=5, b=5, l=5, r=5),
                height=280,
                showlegend=True,
                legend=dict(
                    orientation="v", yanchor="middle", y=0.5, xanchor="left", x=0.92,
                    font=dict(size=10, color="#1E293B")
                ),
                font=dict(size=11, color="#1E293B"),
                annotations=[dict(
                    text=f"<b>${total_p/1e6:.2f}M</b><br><span style='color:#94A3B8; font-size:11px; font-weight:500;'>Total</span>",
                    x=0.38, y=0.5, font_size=15, font_family="Inter", showarrow=False
                )]
            )
            fig_pie.update_traces(textinfo='none')
            st.plotly_chart(fig_pie, use_container_width=True, config={"displayModeBar": False})
            st.markdown("</div>", unsafe_allow_html=True)

        # Tables Row
        table_col1, table_col2 = st.columns(2)
        with table_col1:
            st.markdown('<div class="custom-table-container">', unsafe_allow_html=True)
            tbl_h1, tbl_h2 = st.columns([5, 3])
            with tbl_h1:
                st.markdown('<h3 class="table-title">Recent Invoices</h3>', unsafe_allow_html=True)
            with tbl_h2:
                # Active Streamlit Button acting as link
                if st.button("🔍 View All Invoices", key="btn_view_invs"):
                    st.session_state.page_index = 1
                    st.rerun()
            
            in_html = "<table class='custom-table'><thead><tr><th>Invoice ID</th><th>Vendor</th><th>Issue Date</th><th>Due Date</th><th>Amount</th><th>Status</th></tr></thead><tbody>"
            for _, row in data["df_recent"].iterrows():
                status_class = "badge-paid"
                if row['payment_status'] == "Overdue":
                    status_class = "badge-overdue"
                elif row['payment_status'] == "Disputed":
                    status_class = "badge-disputed"
                in_html += f"""
                <tr>
                    <td><span class='link-id'>{row['invoice_id']}</span></td>
                    <td>{row['vendor_name']}</td>
                    <td>{pd.to_datetime(row['issue_date']).strftime('%b %d, %Y')}</td>
                    <td>{pd.to_datetime(row['due_date']).strftime('%b %d, %Y')}</td>
                    <td><b>${row['amount']:,.0f}</b></td>
                    <td><span class='{status_class}'>{row['payment_status']}</span></td>
                </tr>
                """
            in_html += "</tbody></table></div>"
            st.markdown(in_html, unsafe_allow_html=True)

        with table_col2:
            st.markdown('<div class="custom-table-container">', unsafe_allow_html=True)
            tbl_h3, tbl_h4 = st.columns([5, 4])
            with tbl_h3:
                st.markdown('<h3 class="table-title">High Risk Transactions</h3>', unsafe_allow_html=True)
            with tbl_h4:
                # Active Streamlit Button acting as link
                if st.button("🔄 View All Transactions", key="btn_view_txns"):
                    st.session_state.page_index = 2
                    st.rerun()
            
            risk_html = "<table class='custom-table'><thead><tr><th>Transaction ID</th><th>Invoice ID</th><th>Vendor</th><th>Amount</th><th>Risk Score</th><th>Date</th></tr></thead><tbody>"
            for _, row in data["df_risk"].iterrows():
                risk_html += f"""
                <tr>
                    <td><span class='link-id'>{row['transaction_id']}</span></td>
                    <td>{row['invoice_id']}</td>
                    <td>{row['vendor_name']}</td>
                    <td><b>${row['amount']:,.0f}</b></td>
                    <td><span class='badge-risk-high'>{row['risk_score']:.2f}</span></td>
                    <td>{pd.to_datetime(row['issue_date']).strftime('%b %d, %Y')}</td>
                </tr>
                """
            risk_html += "</tbody></table></div>"
            st.markdown(risk_html, unsafe_allow_html=True)

        # Status Row
        status_cols = st.columns(4)
        with status_cols[0]:
            render_bottom_status_card("✅", "Data Quality Score", "98.0%", "Excellent", "#10B981")
        with status_cols[1]:
            render_bottom_status_card("⚠️", "Error Records", "98 Records", "Needs Review", "#F59E0B")
        with status_cols[2]:
            render_bottom_status_card("📊", "Total Records Processed", "10,000 Rows", "This Week", "#64748B")
        with status_cols[3]:
            render_bottom_status_card("⏱️", "Last ETL Run", "July 16, 2026 04:26 PM", "Successful", "#10B981")

    # ---------------------------------------------------------
    # ROUTE: INVOICES PAGE (1)
    # ---------------------------------------------------------
    elif st.session_state.page_index == 1:
        st.markdown('<h1 style="margin: 0; font-size: 26px; color: #0F172A; font-weight: 800;">Invoices Registry</h1>', unsafe_allow_html=True)
        st.markdown("Explore and search all corporate sales invoices processed by the ETL engine.")
        st.markdown("---")
        
        # Load all invoices
        conn = sqlite3.connect(DB_FILE)
        df_all_invs = pd.read_sql_query("SELECT * FROM invoices ORDER BY issue_date DESC;", conn)
        conn.close()
        
        # Filters row
        f_col1, f_col2, f_col3 = st.columns(3)
        with f_col1:
            search_query = st.text_input("🔍 Search by Vendor or Invoice ID:", "")
        with f_col2:
            status_filter = st.selectbox("Filter Status:", ["All Statuses"] + list(df_all_invs["payment_status"].unique()))
        with f_col3:
            st.markdown("<div style='height:28px;'></div>", unsafe_allow_html=True)
            # Active CSV Download for Invoices only
            csv_data = df_all_invs.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Export Current View",
                data=csv_data,
                file_name="invoices_registry.csv",
                mime="text/csv"
            )
            
        # Apply filters
        df_filtered_invs = df_all_invs.copy()
        if search_query:
            df_filtered_invs = df_filtered_invs[
                df_filtered_invs["invoice_id"].str.contains(search_query, case=False) |
                df_filtered_invs["vendor_name"].str.contains(search_query, case=False)
            ]
        if status_filter != "All Statuses":
            df_filtered_invs = df_filtered_invs[df_filtered_invs["payment_status"] == status_filter]
            
        st.dataframe(df_filtered_invs, use_container_width=True, hide_index=True)
        
    # ---------------------------------------------------------
    # ROUTE: TRANSACTIONS PAGE (2)
    # ---------------------------------------------------------
    elif st.session_state.page_index == 2:
        st.markdown('<h1 style="margin: 0; font-size: 26px; color: #0F172A; font-weight: 800;">Transactions Registry</h1>', unsafe_allow_html=True)
        st.markdown("Audit payment gateway transactional histories and model risk metrics.")
        st.markdown("---")
        
        conn = sqlite3.connect(DB_FILE)
        df_all_txns = pd.read_sql_query("SELECT * FROM transactions ORDER BY risk_score DESC;", conn)
        conn.close()
        
        f_col1, f_col2, f_col3 = st.columns(3)
        with f_col1:
            search_txn = st.text_input("🔍 Search Transaction ID:", "")
        with f_col2:
            gateway_filter = st.selectbox("Filter Payment Method:", ["All Methods"] + list(df_all_txns["payment_gateway"].unique()))
        with f_col3:
            risk_threshold = st.slider("Filter Minimum Risk Score:", 0.0, 1.0, 0.0, 0.05)
            
        df_filtered_txns = df_all_txns.copy()
        if search_txn:
            df_filtered_txns = df_filtered_txns[df_filtered_txns["transaction_id"].str.contains(search_txn, case=False)]
        if gateway_filter != "All Methods":
            df_filtered_txns = df_filtered_txns[df_filtered_txns["payment_gateway"] == gateway_filter]
        df_filtered_txns = df_filtered_txns[df_filtered_txns["risk_score"] >= risk_threshold]
        
        st.dataframe(df_filtered_txns, use_container_width=True, hide_index=True)

    # ---------------------------------------------------------
    # ROUTE: VENDORS PAGE (3)
    # ---------------------------------------------------------
    elif st.session_state.page_index == 3:
        st.markdown('<h1 style="margin: 0; font-size: 26px; color: #0F172A; font-weight: 800;">Vendor Performance Accounts</h1>', unsafe_allow_html=True)
        st.markdown("Inspect performance metrics mapped per supplier entity.")
        st.markdown("---")
        
        conn = sqlite3.connect(DB_FILE)
        df_vendors = pd.read_sql_query(
            """
            SELECT 
                vendor_name AS 'Vendor Name', 
                COUNT(distinct invoice_id) AS 'Total Invoices', 
                SUM(amount) AS 'Total Gross Amount',
                SUM(processing_fee) AS 'Total Fees Paid',
                SUM(net_revenue) AS 'Total Net Amount',
                AVG(days_to_pay) AS 'Average Term Days'
            FROM view_financial_ops_joined 
            GROUP BY vendor_name 
            ORDER BY SUM(net_revenue) DESC;
            """,
            conn
        )
        conn.close()
        
        st.dataframe(
            df_vendors.style.format({
                "Total Gross Amount": "${:,.2f}",
                "Total Fees Paid": "${:,.2f}",
                "Total Net Amount": "${:,.2f}",
                "Average Term Days": "{:.1f} Days"
            }),
            use_container_width=True,
            hide_index=True
        )

    # ---------------------------------------------------------
    # ROUTE: RISK MONITOR PAGE (4)
    # ---------------------------------------------------------
    elif st.session_state.page_index == 4:
        st.markdown('<h1 style="margin: 0; font-size: 26px; color: #0F172A; font-weight: 800;">Risk Monitor</h1>', unsafe_allow_html=True)
        st.markdown("Audit high risk billing and payment threshold profiles.")
        st.markdown("---")
        
        conn = sqlite3.connect(DB_FILE)
        df_risk_all = pd.read_sql_query(
            "SELECT * FROM view_financial_ops_joined WHERE risk_score IS NOT NULL ORDER BY risk_score DESC;",
            conn
        )
        conn.close()
        
        # Risk Distribution Histogram
        st.subheader("📊 Transaction Risk Score Frequency Profile")
        fig_hist = px.histogram(
            df_risk_all, x="risk_score", nbins=20,
            color_discrete_sequence=["#EF4444"], # Red theme
            labels={"risk_score": "Risk Score Value"}
        )
        fig_hist.update_layout(
            plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
            xaxis_showgrid=True, xaxis_gridcolor="#F1F5F9",
            yaxis_showgrid=True, yaxis_gridcolor="#F1F5F9"
        )
        st.plotly_chart(fig_hist, use_container_width=True)
        
        st.subheader("🚨 Priority Invoices with Risk Score >= 0.80")
        df_critical = df_risk_all[df_risk_all["risk_score"] >= 0.80]
        st.dataframe(df_critical, use_container_width=True, hide_index=True)
