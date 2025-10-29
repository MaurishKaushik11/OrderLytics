""
E-commerce Data Generator

This module generates synthetic e-commerce order data for testing and demonstration purposes.
"""
import os
import random
import pandas as pd
import numpy as np
from faker import Faker
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional

# Initialize faker
fake = Faker()

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

# Product catalog
PRODUCT_CATALOG = [
    {
        "id": i + 1,
        "name": f"{fake.word().capitalize()} {random.choice(['T-Shirt', 'Jeans', 'Shoes', 'Watch', 'Headphones', 'Laptop', 'Phone', 'Tablet'])}",
        "category": random.choice(["Electronics", "Fashion", "Home", "Beauty", "Sports"]),
        "base_price": round(random.uniform(10, 1000), 2),
        "cost": round(random.uniform(5, 800), 2)
    }
    for i in range(50)  # 50 unique products
]

# Customer data
CUSTOMERS = [
    {
        "id": i + 1,
        "name": fake.name(),
        "email": fake.email(),
        "join_date": fake.date_between(start_date='-2y', end_date='today')
    }
    for i in range(1000)  # 1000 unique customers
]

# Coupon data
COUPONS = [
    {"code": f"WELCOME{random.randint(10, 99)}", "discount_percent": 10, "min_purchase": 0},
    {"code": f"SAVE20_{random.randint(10,99)}", "discount_percent": 20, "min_purchase": 100},
    {"code": f"BIGSAVE{random.randint(10,99)}", "discount_percent": 30, "min_purchase": 200},
    {"code": f"FREESHIP{random.randint(10,99)}", "discount_percent": 0, "min_purchase": 50, "free_shipping": True},
    {"code": "", "discount_percent": 0, "min_purchase": 0}  # No coupon
]

# Payment methods
PAYMENT_METHODS = ["Credit Card", "PayPal", "Bank Transfer", "Cash on Delivery"]

# Order statuses with weights
ORDER_STATUSES = [
    ("Completed", 0.6),
    ("Processing", 0.1),
    ("Shipped", 0.1),
    ("Delivered", 0.15),
    ("Cancelled", 0.05)
]

def generate_orders(num_orders: int = 100000) -> pd.DataFrame:
    """
    Generate synthetic e-commerce order data.
    
    Args:
        num_orders: Number of orders to generate
        
    Returns:
        DataFrame containing the generated order data
    """
    orders = []
    order_id = 1000
    
    # Pre-calculate status choices with weights
    status_choices, status_weights = zip(*ORDER_STATUSES)
    
    for _ in range(num_orders):
        # Random order date in the last 2 years
        order_date = fake.date_time_between(start_date='-2y', end_date='now')
        
        # Select random customer
        customer = random.choice(CUSTOMERS)
        
        # Generate 1-5 order items per order (weighted towards fewer items)
        num_items = random.choices([1, 2, 3, 4, 5], weights=[0.5, 0.25, 0.15, 0.07, 0.03])[0]
        order_items = random.choices(PRODUCT_CATALOG, k=num_items)
        
        # Calculate order totals
        subtotal = sum(item['base_price'] for item in order_items)
        
        # Randomly apply coupon (20% chance)
        coupon = random.choices(COUPONS, weights=[0.1, 0.05, 0.03, 0.02, 0.8])[0]
        
        # Apply coupon if minimum purchase met
        discount = 0
        shipping_cost = round(random.uniform(0, 20), 2)  # Default shipping cost
        
        if subtotal >= coupon.get('min_purchase', 0):
            if coupon.get('free_shipping', False):
                shipping_cost = 0
            discount = round(subtotal * (coupon['discount_percent'] / 100), 2)
        
        # Calculate final total
        total = subtotal + shipping_cost - discount
        
        # Calculate total cost (for profit calculation)
        total_cost = sum(item['cost'] for item in order_items) + shipping_cost
        
        # Create order
        order = {
            "order_id": f"ORD{order_id}",
            "order_date": order_date.strftime("%Y-%m-%d %H:%M:%S"),
            "customer_id": customer["id"],
            "customer_name": customer["name"],
            "customer_email": customer["email"],
            "shipping_address": fake.address().replace("\n", ", "),
            "product_id": "|".join([str(item['id']) for item in order_items]),
            "product_name": " | ".join([item['name'] for item in order_items]),
            "category": " | ".join(list(set([item['category'] for item in order_items]))),
            "quantity": len(order_items),
            "subtotal": round(subtotal, 2),
            "shipping_cost": shipping_cost,
            "discount_amount": discount,
            "total_price": round(total, 2),
            "total_cost": round(total_cost, 2),
            "profit": round(total - total_cost, 2),
            "coupon_code": coupon['code'],
            "payment_method": random.choice(PAYMENT_METHODS),
            "order_status": random.choices(status_choices, weights=status_weights)[0]
        }
        
        orders.append(order)
        order_id += 1
    
    return pd.DataFrame(orders)

def save_to_csv(df: pd.DataFrame, filename: str = "ecommerce_orders.csv") -> None:
    """
    Save the generated data to a CSV file.
    
    Args:
        df: DataFrame to save
        filename: Output filename
    """
    df.to_csv(filename, index=False)
    print(f"Data saved to {os.path.abspath(filename)}")
    print(f"Total orders generated: {len(df):,}")

def main():
    """Main function to generate and save the data."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Generate synthetic e-commerce order data.')
    parser.add_argument('--num-orders', type=int, default=100000,
                       help='Number of orders to generate (default: 100,000)')
    parser.add_argument('--output', type=str, default='ecommerce_orders.csv',
                       help='Output CSV file path (default: ecommerce_orders.csv)')
    
    args = parser.parse_args()
    
    print(f"Generating {args.num_orders:,} synthetic e-commerce orders...")
    df = generate_orders(args.num_orders)
    save_to_csv(df, args.output)
    
    # Print sample data
    print("\nSample data:")
    print(df.head(2).transpose())

if __name__ == "__main__":
    main()
