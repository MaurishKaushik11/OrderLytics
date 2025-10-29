"""
E-commerce Analytics Dashboard

This Streamlit application provides interactive visualizations for e-commerce order data.
"""
import os
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from typing import List, Optional, Tuple

# Import local modules
from src.utils import detect_potential_fraud, filter_data, calculate_metrics

# Set page config
st.set_page_config(
    page_title="E-commerce Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main .block-container {
        padding-top: 1.5rem;
        padding-bottom: 1.5rem;
    }
    .stDataFrame {
        width: 100%;
    }
    .metric-card {
        background-color: #f8f9fa;
        border-radius: 10px;
        padding: 15px;
        margin-bottom: 15px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .stProgress > div > div > div > div {
        background-color: #4CAF50;
    }
    .stProgress > div > div > div {
        background-color: #e0e0e0;
    }
    .stProgress > div > div > div > div > div {
        color: #000000;
    }
</style>
""", unsafe_allow_html=True)

# Constants
DEFAULT_DATA_FILE = "ecommerce_orders.csv"
DATE_FORMAT = "%Y-%m-%d"

# Helper functions
def load_data(file_path: str) -> pd.DataFrame:
    """Load and preprocess the data. If file doesn't exist, generate sample data."""
    try:
        if not os.path.exists(file_path):
            st.warning("No data file found. Generating sample data...")
            from src.data_generator import generate_orders
            df = generate_orders(1000)  # Generate 1000 sample orders
            df.to_csv(file_path, index=False)
            st.success(f"Generated sample data with {len(df)} records at {file_path}")
        else:
            df = pd.read_csv(file_path, parse_dates=['order_date'])
        
        # Ensure datetime is in the right format
        if not pd.api.types.is_datetime64_any_dtype(df['order_date']):
            df['order_date'] = pd.to_datetime(df['order_date'])
            
        # Sort by date
        df = df.sort_values('order_date')
        
        # Calculate profit if not already present
        if 'profit' not in df.columns and 'total_cost' in df.columns:
            df['profit'] = df['total_price'] - df['total_cost']
            
        return df
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        return pd.DataFrame()

def setup_sidebar(df: pd.DataFrame) -> dict:
    """Set up the sidebar with filters."""
    st.sidebar.title("🔍 Filters")
    
    # Date range filter
    min_date = df['order_date'].min().date()
    max_date = df['order_date'].max().date()
    
    date_range = st.sidebar.date_input(
        "📅 Date Range",
        [min_date, max_date],
        min_value=min_date,
        max_value=max_date
    )
    
    # Category filter
    categories = ['All'] + sorted(df['category'].str.split('|').explode().str.strip().unique())
    selected_categories = st.sidebar.multiselect(
        '📦 Categories', 
        categories, 
        default='All',
        help="Filter by product categories"
    )
    
    # Order status filter
    statuses = ['All'] + sorted(df['order_status'].unique())
    selected_status = st.sidebar.multiselect(
        '📊 Order Status', 
        statuses, 
        default='All',
        help="Filter by order status"
    )
    
    # Price range filter
    min_price = float(df['total_price'].min())
    max_price = float(df['total_price'].max())
    price_range = st.sidebar.slider(
        '💰 Price Range',
        min_value=min_price,
        max_value=max_price,
        value=(min_price, max_price),
        step=1.0,
        help="Filter by order total price"
    )
    
    # Payment method filter
    payment_methods = ['All'] + sorted(df['payment_method'].unique())
    selected_payment = st.sidebar.multiselect(
        '💳 Payment Method',
        payment_methods,
        default='All',
        help="Filter by payment method"
    )
    
    return {
        'date_range': date_range,
        'categories': selected_categories,
        'statuses': selected_status,
        'price_range': price_range,
        'payment_methods': selected_payment
    }

def display_kpi_metrics(metrics: dict) -> None:
    """Display key performance indicator metrics."""
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("📦 Total Orders", f"{metrics.get('total_orders', 0):,}")
    with col2:
        st.metric("💰 Total Revenue", f"${metrics.get('total_revenue', 0):,.2f}")
    with col3:
        st.metric("💵 Total Profit", f"${metrics.get('total_profit', 0):,.2f}")
    with col4:
        st.metric("📊 Avg. Order Value", f"${metrics.get('avg_order_value', 0):,.2f}")

def plot_sales_trends(df: pd.DataFrame) -> None:
    """Plot sales trends over time."""
    st.subheader("📈 Sales Trends")
    
    # Resample data by day
    df_daily = df.set_index('order_date').resample('D').agg({
        'total_price': 'sum',
        'order_id': 'count',
        'profit': 'sum'
    }).reset_index()
    
    # Create tabs for different views
    tab1, tab2, tab3 = st.tabs(["Revenue", "Orders", "Profit"])
    
    with tab1:
        fig = px.line(
            df_daily, 
            x='order_date', 
            y='total_price',
            title='Daily Revenue',
            labels={'order_date': 'Date', 'total_price': 'Revenue ($)'}
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with tab2:
        fig = px.bar(
            df_daily, 
            x='order_date', 
            y='order_id',
            title='Daily Order Volume',
            labels={'order_date': 'Date', 'order_id': 'Number of Orders'}
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with tab3:
        fig = px.area(
            df_daily, 
            x='order_date', 
            y='profit',
            title='Daily Profit',
            labels={'order_date': 'Date', 'profit': 'Profit ($)'}
        )
        st.plotly_chart(fig, use_container_width=True)

def plot_product_analysis(df: pd.DataFrame) -> None:
    """Plot product and category analysis."""
    st.subheader("📦 Product Analysis")
    
    # Get top products by revenue
    df_products = df.explode('product_name')
    df_products['product_name'] = df_products['product_name'].str.split('|').str[0]
    
    top_products = df_products.groupby('product_name').agg({
        'total_price': 'sum',
        'order_id': 'count',
        'profit': 'sum'
    }).nlargest(10, 'total_price').reset_index()
    
    # Create tabs for different views
    tab1, tab2 = st.tabs(["By Revenue", "By Category"])
    
    with tab1:
        fig = px.bar(
            top_products, 
            x='total_price', 
            y='product_name',
            orientation='h',
            title='Top Products by Revenue',
            labels={'product_name': 'Product', 'total_price': 'Revenue ($)'},
            color='profit',
            color_continuous_scale='Blugrn'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with tab2:
        # Get top categories by revenue
        df_categories = df.explode('category')
        df_categories['category'] = df_categories['category'].str.split('|').str[0]
        
        top_categories = df_categories.groupby('category').agg({
            'total_price': 'sum',
            'order_id': 'count',
            'profit': 'sum'
        }).reset_index()
        
        fig = px.pie(
            top_categories, 
            values='total_price', 
            names='category',
            title='Revenue by Category',
            hover_data=['order_id'],
            labels={'order_id': 'Number of Orders'}
        )
        st.plotly_chart(fig, use_container_width=True)

def plot_fraud_analysis(df: pd.DataFrame) -> None:
    """Plot fraud analysis."""
    st.subheader("🕵️‍♂️ Fraud Detection")
    
    # Detect potential fraud
    df_fraud = detect_potential_fraud(df)
    
    # Show high-risk orders
    high_risk = df_fraud[df_fraud['fraud_score'] > 3].sort_values('fraud_score', ascending=False)
    
    if not high_risk.empty:
        st.warning(f"⚠️ Found {len(high_risk)} potentially fraudulent orders")
        
        # Show top 5 high-risk orders
        st.dataframe(
            high_risk[['order_id', 'customer_email', 'total_price', 'fraud_score', 'fraud_reason']].head(),
            column_config={
                'order_id': 'Order ID',
                'customer_email': 'Customer Email',
                'total_price': 'Amount ($)',
                'fraud_score': 'Risk Score',
                'fraud_reason': 'Reasons'
            },
            use_container_width=True
        )
        
        # Plot fraud score distribution
        fig = px.histogram(
            df_fraud, 
            x='fraud_score',
            title='Distribution of Fraud Risk Scores',
            labels={'fraud_score': 'Fraud Risk Score', 'count': 'Number of Orders'},
            color_discrete_sequence=['#ff4b4b']
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.success("✅ No high-risk orders detected")

def main():
    """Main function to run the Streamlit app."""
    st.title("📊 E-commerce Analytics Dashboard")
    
    # File upload
    st.sidebar.title("📂 Data Source")
    uploaded_file = st.sidebar.file_uploader("Upload CSV", type=["csv"])
    
    # Use default file if no file is uploaded
    file_path = uploaded_file if uploaded_file is not None else DEFAULT_DATA_FILE
    
    # Check if file exists
    if not os.path.exists(file_path) and not uploaded_file:
        st.warning(f"No data file found. Please run 'generate_data.py' first or upload a CSV file.")
        return
    
    # Load data
    with st.spinner('Loading data...'):
        df = load_data(file_path)
    
    if df.empty:
        st.error("Failed to load data. Please check the file format and try again.")
        return
    
    # Set up sidebar filters
    filters = setup_sidebar(df)
    
    # Apply filters
    filtered_df = filter_data(
        df,
        date_range=filters['date_range'],
        categories=filters['categories'],
        statuses=filters['statuses'],
        min_amount=filters['price_range'][0],
        max_amount=filters['price_range'][1]
    )
    
    # Apply payment method filter
    if 'All' not in filters['payment_methods'] and filters['payment_methods']:
        filtered_df = filtered_df[filtered_df['payment_method'].isin(filters['payment_methods'])]
    
    # Calculate metrics
    metrics = calculate_metrics(filtered_df)
    
    # Display KPI metrics
    display_kpi_metrics(metrics)
    
    # Create tabs for different sections
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview", "📈 Sales Trends", "📦 Products", "🕵️‍♂️ Fraud Detection"])
    
    with tab1:
        st.subheader("📝 Order Summary")
        
        # Show filtered data
        st.dataframe(
            filtered_df[['order_id', 'order_date', 'customer_name', 'total_price', 'order_status']].sort_values('order_date', ascending=False).head(10),
            column_config={
                'order_id': 'Order ID',
                'order_date': 'Order Date',
                'customer_name': 'Customer',
                'total_price': 'Amount ($)',
                'order_status': 'Status'
            },
            use_container_width=True
        )
        
        # Show order status distribution
        status_dist = pd.DataFrame(
            filtered_df['order_status'].value_counts()
        ).reset_index()
        status_dist.columns = ['Status', 'Count']
        
        fig = px.pie(
            status_dist, 
            values='Count', 
            names='Status',
            title='Order Status Distribution'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with tab2:
        plot_sales_trends(filtered_df)
    
    with tab3:
        plot_product_analysis(filtered_df)
    
    with tab4:
        plot_fraud_analysis(filtered_df)
    
    # Add a footer
    st.markdown("---")
    st.markdown("### About")
    st.markdown(
        "This dashboard provides analytics for e-commerce order data. "
        "Use the filters in the sidebar to explore the data. "
        "Generated data is for demonstration purposes only."
    )

if __name__ == "__main__":
    main()
