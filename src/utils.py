"""
Utility functions for the e-commerce analytics dashboard.
"""
from typing import List, Dict, Any, Optional
import pandas as pd


def detect_potential_fraud(df: pd.DataFrame) -> pd.DataFrame:
    """
    Identify potentially fraudulent orders based on various heuristics.
    
    Args:
        df: DataFrame containing order data
        
    Returns:
        DataFrame with additional 'fraud_score' and 'fraud_reason' columns
    """
    # Make a copy to avoid SettingWithCopyWarning
    df = df.copy()
    
    # Initialize fraud score and reason columns
    df['fraud_score'] = 0
    df['fraud_reason'] = ''
    
    # 1. High value orders with high discounts
    high_value = df['total_price'] > df['total_price'].quantile(0.99)
    high_discount = df['discount_amount'] > 0
    df.loc[high_value & high_discount, 'fraud_score'] += 3
    df.loc[high_value & high_discount, 'fraud_reason'] += 'High value with discount; '
    
    # 2. Multiple orders from same customer
    customer_order_counts = df['customer_email'].value_counts()
    frequent_customers = customer_order_counts[customer_order_counts > 5].index
    df.loc[df['customer_email'].isin(frequent_customers), 'fraud_score'] += 2
    df.loc[df['customer_email'].isin(frequent_customers), 'fraud_reason'] += 'Frequent customer; '
    
    # 3. Orders with multiple payment methods
    payment_counts = df.groupby('customer_email')['payment_method'].nunique()
    multiple_payments = payment_counts[payment_counts > 2].index
    df.loc[df['customer_email'].isin(multiple_payments), 'fraud_score'] += 2
    df.loc[df['customer_email'].isin(multiple_payments), 'fraud_reason'] += 'Multiple payment methods; '
    
    # 4. Expedited shipping on high-value orders
    expedited_high_value = (
        (df['shipping_cost'] > df['shipping_cost'].quantile(0.9)) & 
        (df['total_price'] > df['total_price'].quantile(0.9))
    )
    df.loc[expedited_high_value, 'fraud_score'] += 1
    df.loc[expedited_high_value, 'fraud_reason'] += 'Expedited shipping on high value; '
    
    # 5. Large number of items in a single order
    large_orders = df['quantity'] > df['quantity'].quantile(0.99)
    df.loc[large_orders, 'fraud_score'] += 1
    df.loc[large_orders, 'fraud_reason'] += 'Large number of items; '
    
    # Clean up reasons
    df['fraud_reason'] = df['fraud_reason'].str.rstrip('; ')
    
    return df


def filter_data(
    df: pd.DataFrame,
    date_range: Optional[tuple] = None,
    categories: Optional[List[str]] = None,
    statuses: Optional[List[str]] = None,
    min_amount: Optional[float] = None,
    max_amount: Optional[float] = None
) -> pd.DataFrame:
    """
    Filter the order data based on various criteria.
    
    Args:
        df: Input DataFrame
        date_range: Tuple of (start_date, end_date)
        categories: List of categories to include
        statuses: List of order statuses to include
        min_amount: Minimum order amount
        max_amount: Maximum order amount
        
    Returns:
        Filtered DataFrame
    """
    df = df.copy()
    
    # Convert order_date to datetime if it's not already
    if 'order_date' in df.columns and not pd.api.types.is_datetime64_any_dtype(df['order_date']):
        df['order_date'] = pd.to_datetime(df['order_date'])
    
    # Apply filters
    if date_range and len(date_range) == 2:
        start_date = pd.to_datetime(date_range[0])
        end_date = pd.to_datetime(date_range[1])
        df = df[(df['order_date'] >= start_date) & (df['order_date'] <= end_date)]
    
    if categories and 'All' not in categories:
        category_filter = df['category'].str.contains('|'.join(categories), case=False, na=False)
        df = df[category_filter]
    
    if statuses and 'All' not in statuses:
        df = df[df['order_status'].isin(statuses)]
    
    if min_amount is not None:
        df = df[df['total_price'] >= min_amount]
    
    if max_amount is not None:
        df = df[df['total_price'] <= max_amount]
    
    return df


def calculate_metrics(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Calculate key metrics from the order data.
    
    Args:
        df: Input DataFrame with order data
        
    Returns:
        Dictionary of calculated metrics
    """
    if df.empty:
        return {}
    
    metrics = {
        'total_orders': len(df),
        'total_revenue': df['total_price'].sum(),
        'total_profit': df['profit'].sum(),
        'avg_order_value': df['total_price'].mean(),
        'conversion_rate': 0,  # Would need session data for actual conversion rate
        'top_category': df['category'].value_counts().idxmax() if not df['category'].empty else 'N/A',
        'top_product': df['product_name'].value_counts().idxmax() if not df['product_name'].empty else 'N/A',
        'avg_discount': df['discount_amount'].mean(),
        'order_status_distribution': df['order_status'].value_counts().to_dict()
    }
    
    return metrics
