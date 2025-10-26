# 03_streamlit_dashboard.py
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import os
import subprocess

# Load environment variables
load_dotenv()

# Database connection
engine = create_engine(
    f"postgresql://{os.getenv('DB_USER')}:{os.getenv('DB_PASS')}@"
    f"{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
)

# Page config
st.set_page_config(
    page_title="E-Commerce Revenue Dashboard",
    page_icon="Chart",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------- AUTO-RUN PIPELINE IF NO DATA ----------
def ensure_data():
    with engine.connect() as conn:
        result = conn.execute(text("SELECT to_regclass('public.raw_transactions');"))
        if result.fetchone()[0] is None:
            st.warning("No raw data found. Running data generation and processing...")
            with st.spinner("Generating raw data..."):
                subprocess.run(["python", "01_data_generation.py"], cwd=os.path.dirname(__file__), check=True)
            with st.spinner("Processing data..."):
                subprocess.run(["python", "02_data_processing.py"], cwd=os.path.dirname(__file__), check=True)
            st.success("Data pipeline completed!")
            st.rerun()

ensure_data()

# ---------- LOAD DATA ----------
@st.cache_data(ttl=600)
def load_data():
    return {
        'monthly': pd.read_sql('SELECT * FROM monthly_revenue', engine),
        'category': pd.read_sql('SELECT * FROM category_revenue', engine),
        'country': pd.read_sql('SELECT * FROM country_revenue', engine),
        'quarterly': pd.read_sql('SELECT * FROM quarterly_revenue', engine),
        'products': pd.read_sql('SELECT * FROM top_products', engine),
        'customers': pd.read_sql('SELECT * FROM customer_metrics', engine),
    }

data = load_data()

# Convert date columns
data['monthly']['date'] = pd.to_datetime(data['monthly']['date'])
data['category']['date'] = pd.to_datetime(data['category']['date'])

# ---------- CHART FUNCTIONS ----------
def create_monthly_revenue_chart(df):
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df['date'],
        y=df['total_revenue'],
        mode='lines+markers',
        line=dict(color='#1f77b4', width=3),
        marker=dict(size=8),
        hovertemplate='<b>%{x|%B %Y}</b><br>Revenue: $%{y:,.0f}<extra></extra>'
    ))
    fig.update_layout(
        title='Monthly Revenue Trends',
        xaxis_title='Month',
        yaxis_title='Revenue (USD)',
        yaxis=dict(tickformat='$,.0f'),
        plot_bgcolor='white',
        hovermode='x unified'
    )
    return fig

def create_category_revenue_chart(df):
    fig = px.line(
        df, x='date', y='total_revenue', color='category',
        title='Revenue by Product Category',
        labels={'total_revenue': 'Revenue (USD)', 'date': 'Month'},
        color_discrete_sequence=px.colors.qualitative.Set2
    )
    fig.update_traces(mode='lines+markers', marker=dict(size=6))
    fig.update_layout(
        yaxis=dict(tickformat='$,.0f'),
        plot_bgcolor='white',
        legend_title='Category',
        hovermode='x unified'
    )
    return fig

def create_quarterly_chart(df):
    colors = ['#3498db' if '2022' in q else '#e74c3c' for q in df['quarter_label']]
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=df['quarter_label'],
        y=df['total_revenue'],
        marker_color=colors,
        hovertemplate='<b>%{x}</b><br>Revenue: $%{y:,.0f}<extra></extra>'
    ))
    fig.update_layout(
        title='Quarterly Revenue Comparison',
        xaxis_title='Quarter',
        yaxis_title='Revenue (USD)',
        yaxis=dict(tickformat='$,.0f'),
        plot_bgcolor='white'
    )
    return fig

def create_top_products_chart(df):
    top_10 = df.head(10)
    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=top_10['product_name'],
        x=top_10['total_revenue'],
        orientation='h',
        marker_color='#9b59b6',
        hovertemplate='<b>%{y}</b><br>Revenue: $%{x:,.0f}<extra></extra>'
    ))
    fig.update_layout(
        title='Top 10 Products by Revenue',
        xaxis_title='Revenue (USD)',
        yaxis_title='Product',
        xaxis=dict(tickformat='$,.0f'),
        plot_bgcolor='white',
        yaxis={'categoryorder': 'total ascending'}
    )
    return fig

# ---------- COUNTRY-LEVEL CHARTS ----------
def country_revenue_bar(df):
    df = df.sort_values('total_revenue', ascending=False)
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=df['country'],
        y=df['total_revenue'],
        marker_color='#2ecc71',
        hovertemplate='<b>%{x}</b><br>Revenue: $%{y:,.0f}<extra></extra>'
    ))
    fig.update_layout(
        title='Total Revenue by Country',
        xaxis_title='Country',
        yaxis_title='Revenue (USD)',
        yaxis=dict(tickformat='$,.0f'),
        plot_bgcolor='white'
    )
    return fig

def country_aov_bar(df):
    df = df.sort_values('avg_order_value', ascending=False)
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=df['country'],
        y=df['avg_order_value'],
        marker_color='#3498db',
        hovertemplate='<b>%{x}</b><br>Avg Order Value: $%{y:,.2f}<extra></extra>'
    ))
    fig.update_layout(
        title='Average Order Value by Country',
        xaxis_title='Country',
        yaxis_title='AOV (USD)',
        yaxis=dict(tickformat='$,.2f'),
        plot_bgcolor='white'
    )
    return fig

def country_txn_bar(df):
    df = df.sort_values('num_orders', ascending=False)
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=df['country'],
        y=df['num_orders'],
        marker_color='#e67e22',
        hovertemplate='<b>%{x}</b><br>Transactions: %{y:,}<extra></extra>'
    ))
    fig.update_layout(
        title='Transactions by Country',
        xaxis_title='Country',
        yaxis_title='Transactions',
        plot_bgcolor='white'
    )
    return fig

def country_monthly_trend(country):
    query = """
    SELECT DATE_TRUNC('month', invoice_date)::date AS month,
           SUM(revenue) AS total_revenue
    FROM raw_transactions
    WHERE country = %s
    GROUP BY 1
    ORDER BY 1
    """
    df = pd.read_sql(query, engine, params=(country,))  # Fixed: tuple
    if df.empty:
        fig = go.Figure()
        fig.update_layout(
            title=f"No data for {country}",
            xaxis_title='Month',
            yaxis_title='Revenue (USD)',
            plot_bgcolor='white'
        )
        return fig

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df['month'],
        y=df['total_revenue'],
        mode='lines+markers',
        line=dict(color='#9b59b6', width=3),
        marker=dict(size=7),
        hovertemplate='<b>%{x|%b %Y}</b><br>Revenue: $%{y:,.0f}<extra></extra>'
    ))
    fig.update_layout(
        title=f'Monthly Revenue – {country}',
        xaxis_title='Month',
        yaxis_title='Revenue (USD)',
        yaxis=dict(tickformat='$,.0f'),
        plot_bgcolor='white',
        hovermode='x unified'
    )
    return fig

# ---------- SIDEBAR FILTERS ----------
st.sidebar.header("Filters & Options")

# Date range
min_date = data['monthly']['date'].min().date()
max_date = data['monthly']['date'].max().date()
date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# Category filter
all_categories = sorted(data['category']['category'].unique())
selected_categories = st.sidebar.multiselect(
    "Select Categories",
    options=all_categories,
    default=all_categories
)

# Apply filters
start_date = pd.Timestamp(date_range[0])
end_date = pd.Timestamp(date_range[1])

filtered_monthly = data['monthly'][
    (data['monthly']['date'] >= start_date) &
    (data['monthly']['date'] <= end_date)
]

filtered_category = data['category'][
    (data['category']['date'] >= start_date) &
    (data['category']['date'] <= end_date) &
    (data['category']['category'].isin(selected_categories))
]

# ---------- MAIN DASHBOARD ----------
st.title("E-Commerce Revenue Dashboard")
st.markdown("### Interactive Analytics with PostgreSQL Backend")

# KPIs
st.header("Key Performance Indicators")
col1, col2, col3, col4 = st.columns(4)

total_rev = filtered_monthly['total_revenue'].sum()
avg_monthly = filtered_monthly['total_revenue'].mean()
total_txn = filtered_monthly['num_transactions'].sum()
avg_txn_val = filtered_monthly['avg_transaction_value'].mean()

with col1:
    st.metric("Total Revenue", f"${total_rev:,.0f}", delta=f"{filtered_monthly['mom_growth_percent'].mean():.1f}% MoM")
with col2:
    st.metric("Avg Monthly Revenue", f"${avg_monthly:,.0f}")
with col3:
    st.metric("Total Transactions", f"{total_txn:,}")
with col4:
    st.metric("Avg Transaction Value", f"${avg_txn_val:,.2f}")

st.markdown("---")

# Monthly Trend
st.subheader("Monthly Revenue Trends")
st.plotly_chart(create_monthly_revenue_chart(filtered_monthly), use_container_width=True)

# Category + Country (side by side)
st.subheader("Category & Geographic Performance")
col1, col2 = st.columns(2)
with col1:
    st.plotly_chart(create_category_revenue_chart(filtered_category), use_container_width=True)
with col2:
    st.plotly_chart(country_revenue_bar(data['country']), use_container_width=True)

st.markdown("---")

# Country-Level Analytics (CA)
st.subheader("Country-Level Analytics (CA)")

col1, col2, col3 = st.columns(3)
with col1:
    st.plotly_chart(country_aov_bar(data['country']), use_container_width=True)
with col2:
    st.plotly_chart(country_txn_bar(data['country']), use_container_width=True)
with col3:
    st.plotly_chart(create_quarterly_chart(data['quarterly']), use_container_width=True)

# Interactive Country Trend
st.markdown("#### Monthly Revenue Trend by Country")
selected_country = st.selectbox("Select Country", options=sorted(data['country']['country'].unique()))
st.plotly_chart(country_monthly_trend(selected_country), use_container_width=True)

st.markdown("---")

# Additional Insights
st.subheader("Additional Insights")
col1, col2 = st.columns(2)
with col1:
    st.plotly_chart(create_top_products_chart(data['products']), use_container_width=True)
with col2:
    top_customers = data['customers'].head(10)
    fig = px.bar(
        top_customers, x='total_spent', y='customer_id',
        orientation='h', title='Top 10 Customers by Spend',
        labels={'total_spent': 'Total Spent (USD)', 'customer_id': 'Customer'},
        color='total_spent', color_continuous_scale='Viridis'
    )
    fig.update_layout(yaxis={'categoryorder': 'total ascending'}, plot_bgcolor='white')
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# Data Tables
st.subheader("Detailed Data Tables")
tab1, tab2, tab3, tab4 = st.tabs(["Monthly", "Category", "Country", "Top Products"])

with tab1:
    st.dataframe(filtered_monthly.style.format({
        'total_revenue': '${:,.2f}',
        'avg_transaction_value': '${:,.2f}',
        'mom_growth_percent': '{:.2f}%'
    }), use_container_width=True)

with tab2:
    st.dataframe(filtered_category.style.format({'total_revenue': '${:,.2f}'}), use_container_width=True)

with tab3:
    st.dataframe(data['country'].style.format({
        'total_revenue': '${:,.2f}',
        'avg_order_value': '${:,.2f}'
    }), use_container_width=True)

with tab4:
    st.dataframe(data['products'].style.format({'total_revenue': '${:,.2f}'}), use_container_width=True)

# Footer
st.markdown(
    """
    <div style='text-align: center; color: gray; padding: 30px;'>
        <p>Built with Streamlit • PostgreSQL • Plotly</p>
        <p>Data auto-refreshed from processing pipeline</p>
    </div>
    """,
    unsafe_allow_html=True
)