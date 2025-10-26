"""
03_streamlit_dashboard.py
==========================
Interactive Streamlit dashboard for e-commerce revenue visualization.
Runs data generation and processing if needed.

Usage: streamlit run 03_streamlit_dashboard.py
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
import subprocess
import sys

st.set_page_config(page_title="E-Commerce Revenue Dashboard",
                   page_icon="📊",
                   layout="wide",
                   initial_sidebar_state="expanded")

def check_and_run_processing():
    required_files = ['monthly_revenue.csv', 'category_revenue.csv', 'country_revenue.csv']
    missing_files = [f for f in required_files if not os.path.exists(f)]
    if missing_files:
        st.warning("⚠️ Processed data not found. Running data generation and processing...")
        if not os.path.exists('raw_ecommerce_data.csv'):
            # Run data generation
            subprocess.run([sys.executable, '01_data_generation.py'])
            st.success("✅ Data generated.")
        # Run processing
        subprocess.run([sys.executable, '02_data_processing.py'])
        st.success("✅ Data processed.")
    return True

@st.cache_data
def load_data():
    monthly_revenue = pd.read_csv('monthly_revenue.csv')
    monthly_revenue['Date'] = pd.to_datetime(monthly_revenue['Date'])
    category_revenue = pd.read_csv('category_revenue.csv')
    category_revenue['Date'] = pd.to_datetime(category_revenue['Date'])
    country_revenue = pd.read_csv('country_revenue.csv')
    quarterly_revenue = pd.read_csv('quarterly_revenue.csv')
    top_products = pd.read_csv('top_products.csv')
    customer_metrics = pd.read_csv('customer_metrics.csv')
    return {
        'monthly': monthly_revenue,
        'category': category_revenue,
        'country': country_revenue,
        'quarterly': quarterly_revenue,
        'products': top_products,
        'customers': customer_metrics
    }

def create_monthly_revenue_chart(data):
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=data['Date'],
        y=data['Total_Revenue'],
        mode='lines+markers',
        line=dict(color='#1f77b4', width=3),
        marker=dict(size=8, color='#1f77b4'),
        hovertemplate='<b>%{x|%B %Y}</b><br>Revenue: $%{y:,.0f}<extra></extra>'
    ))
    fig.update_layout(title='Monthly Revenue Trends',
                      xaxis_title='Month',
                      yaxis_title='Revenue (USD)',
                      yaxis=dict(tickformat='$,.0f'),
                      plot_bgcolor='white')
    return fig

def create_category_revenue_chart(data):
    fig = px.line(data, x='Date', y='Total_Revenue', color='Category',
                  title='Revenue Trends by Product Category', labels={'Total_Revenue': 'Revenue (USD)', 'Date': 'Month'},
                  color_discrete_sequence=px.colors.qualitative.Set2)
    fig.update_traces(mode='lines+markers', marker=dict(size=6))
    fig.update_layout(yaxis=dict(tickformat='$,.0f'), plot_bgcolor='white')
    return fig

def create_country_revenue_chart(data):
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=data['Country'],
        y=data['Total_Revenue'],
        marker_color='#2ecc71',
        hovertemplate='<b>%{x}</b><br>Total Revenue: $%{y:,.0f}<extra></extra>'
    ))
    fig.update_layout(title='Total Revenue by Country',
                      xaxis_title='Country',
                      yaxis_title='Revenue (USD)',
                      yaxis=dict(tickformat='$,.0f'),
                      plot_bgcolor='white')
    return fig

def create_quarterly_chart(data):
    colors = ['#3498db' if '2022' in q else '#e74c3c' for q in data['Quarter_Label']]
    fig = go.Figure()
    fig.add_trace(go.Bar(x=data['Quarter_Label'], y=data['Total_Revenue'], marker_color=colors))
    fig.update_layout(title='Quarterly Revenue Comparison', xaxis_title='Quarter',
                      yaxis_title='Revenue (USD)', yaxis=dict(tickformat='$,.0f'), plot_bgcolor='white')
    return fig

def create_top_products_chart(data):
    top_10 = data.head(10)
    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=top_10['Product_Name'],
        x=top_10['Total_Revenue'],
        orientation='h',
        marker_color='#9b59b6'
    ))
    fig.update_layout(title='Top 10 Products by Revenue',
                      xaxis_title='Revenue (USD)',
                      yaxis_title='Product',
                      xaxis=dict(tickformat='$,.0f'), plot_bgcolor='white',
                      yaxis={'categoryorder': 'total ascending'})
    return fig

def main():
    st.title("📊 E-Commerce Revenue Dashboard")
    st.markdown("### Monthly Revenue Trends & Analytics")
    st.markdown("---")
    check_and_run_processing()
    data_dict = load_data()
    # Sidebar filters
    st.sidebar.header("📋 Filters & Options")
    min_date = data_dict['monthly']['Date'].min()
    max_date = data_dict['monthly']['Date'].max()
    date_range = st.sidebar.date_input("Select Date Range", value=(min_date, max_date), min_value=min_date, max_value=max_date)
    all_categories = sorted(data_dict['category']['Category'].unique())
    selected_categories = st.sidebar.multiselect("Select Categories", options=all_categories, default=all_categories)
    if len(date_range) == 2:
        filtered_monthly = data_dict['monthly'][
            (data_dict['monthly']['Date'] >= pd.Timestamp(date_range[0])) &
            (data_dict['monthly']['Date'] <= pd.Timestamp(date_range[1]))]
        filtered_category = data_dict['category'][
            (data_dict['category']['Date'] >= pd.Timestamp(date_range[0])) &
            (data_dict['category']['Date'] <= pd.Timestamp(date_range[1])) &
            (data_dict['category']['Category'].isin(selected_categories))]
    else:
        filtered_monthly = data_dict['monthly']
        filtered_category = data_dict['category']
    st.header("📈 Key Performance Indicators")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        total_revenue = filtered_monthly['Total_Revenue'].sum()
        st.metric("Total Revenue", f"${total_revenue:,.0f}",
                  delta=f"{filtered_monthly['MoM_Growth_Percent'].mean():.1f}% avg growth")
    with col2:
        avg_monthly = filtered_monthly['Total_Revenue'].mean()
        st.metric("Avg Monthly Revenue", f"${avg_monthly:,.0f}")
    with col3:
        total_transactions = filtered_monthly['Num_Transactions'].sum()
        st.metric("Total Transactions", f"{total_transactions:,}")
    with col4:
        avg_transaction = filtered_monthly['Avg_Transaction_Value'].mean()
        st.metric("Avg Transaction Value", f"${avg_transaction:,.2f}")
    st.markdown("---")
    st.header("📊 Revenue Visualizations")
    st.subheader("Monthly Revenue Trends")
    monthly_fig = create_monthly_revenue_chart(filtered_monthly)
    st.plotly_chart(monthly_fig, use_container_width=True)
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Category Performance")
        category_fig = create_category_revenue_chart(filtered_category)
        st.plotly_chart(category_fig, use_container_width=True)
    with col2:
        st.subheader("Geographic Distribution")
        country_fig = create_country_revenue_chart(data_dict['country'])
        st.plotly_chart(country_fig, use_container_width=True)
    st.markdown("---")
    st.header("🔍 Additional Analytics")
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Quarterly Performance")
        quarterly_fig = create_quarterly_chart(data_dict['quarterly'])
        st.plotly_chart(quarterly_fig, use_container_width=True)
    with col2:
        st.subheader("Top Products")
        products_fig = create_top_products_chart(data_dict['products'])
        st.plotly_chart(products_fig, use_container_width=True)
    st.markdown("---")
    st.header("📋 Detailed Data Tables")
    tab1, tab2, tab3, tab4 = st.tabs([
        "Monthly Revenue", "Category Revenue", "Country Revenue", "Top Products"
    ])
    with tab1:
        st.dataframe(filtered_monthly.style.format({
            'Total_Revenue': '${:,.2f}',
            'Avg_Transaction_Value': '${:,.2f}',
            'MoM_Growth_Percent': '{:.2f}%'
        }), use_container_width=True)
    with tab2:
        st.dataframe(filtered_category.style.format({
            'Total_Revenue': '${:,.2f}'
        }), use_container_width=True)
    with tab3:
        st.dataframe(data_dict['country'].style.format({
            'Total_Revenue': '${:,.2f}',
            'Avg_Order_Value': '${:,.2f}'
        }), use_container_width=True)
    with tab4:
        st.dataframe(data_dict['products'].style.format({
            'Total_Revenue': '${:,.2f}'
        }), use_container_width=True)
    st.markdown("---")
    st.markdown(
        "<div style='text-align: center; color: gray; padding: 20px;'>"
        "<p>📊 E-Commerce Revenue Dashboard | Built with Streamlit & Plotly</p>"
        "<p>Data updated automatically from processing pipeline</p>"
        "</div>",
        unsafe_allow_html=True)

if __name__ == "__main__":
    main()
