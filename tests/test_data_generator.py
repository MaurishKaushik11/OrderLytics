import os
import sys
import pandas as pd
import pytest

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.data_generator import generate_orders

def test_generate_orders():
    """Test that generate_orders returns a DataFrame with the expected columns."""
    # Generate a small sample of data
    df = generate_orders(100)  # Generate 100 orders for testing
    
    # Check if the output is a DataFrame
    assert isinstance(df, pd.DataFrame), "Output should be a pandas DataFrame"
    
    # Check if the DataFrame has the expected columns
    expected_columns = [
        'order_id', 'order_date', 'customer_id', 'customer_name', 'customer_email',
        'shipping_address', 'product_id', 'product_name', 'category', 'quantity',
        'subtotal', 'shipping_cost', 'discount_amount', 'total_price', 'coupon_code',
        'payment_method', 'order_status', 'total_cost', 'profit'
    ]
    
    for col in expected_columns:
        assert col in df.columns, f"Expected column '{col}' not found in DataFrame"
    
    # Check if the number of rows matches the requested count
    assert len(df) == 100, f"Expected 100 orders, got {len(df)}"
    
    # Check that all required fields have values
    required_fields = ['order_id', 'customer_name', 'total_price', 'product_name']
    for field in required_fields:
        assert not df[field].isnull().any(), f"Null values found in required field: {field}"
    
    # Check that numeric fields have reasonable values
    assert (df['total_price'] > 0).all(), "All orders should have a positive total price"
    assert (df['profit'] <= df['total_price']).all(), "Profit cannot exceed total price"
    assert (df['discount_amount'] >= 0).all(), "Discount amount should be non-negative"
    
    # Check that order dates are within a reasonable range
    df['order_date'] = pd.to_datetime(df['order_date'])
    min_date = pd.Timestamp('2023-01-01')  # Assuming data is from 2023 onwards
    max_date = pd.Timestamp.now()
    assert (df['order_date'] >= min_date).all(), "Order dates should be after 2023"
    assert (df['order_date'] <= max_date).all(), "Order dates cannot be in the future"

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
