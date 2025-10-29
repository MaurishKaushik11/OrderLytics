# generate_data.py
import pandas as pd
import numpy as np
from faker import Faker
import random
from datetime import datetime, timedelta

# Initialize faker
fake = Faker()

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

# Generate product catalog
products = [
    {
        "id": i+1, 
        "name": f"{fake.word().capitalize()} {random.choice(['T-Shirt', 'Jeans', 'Shoes', 'Watch', 'Headphones'])}",
        "category": random.choice(["Electronics", "Fashion", "Home", "Beauty", "Sports"]),
        "base_price": round(random.uniform(10, 500), 2),
        "cost": round(random.uniform(5, 400), 2)
    } 
    for i in range(50)  # 50 unique products
]

# Generate customer data
customers = [
    {
        "id": i+1,
        "name": fake.name(),
        "email": fake.email(),
        "join_date": fake.date_between(start_date='-2y', end_date='today')
    }
    for i in range(1000)  # 1000 unique customers
]

# Generate order data
def generate_orders(num_orders=100000):
    orders = []
    order_id = 1000
    
    for _ in range(num_orders):
        # Random order date in the last 2 years
        order_date = fake.date_time_between(start_date='-2y', end_date='now')
        
        # Select random customer
        customer = random.choice(customers)
        
        # Generate 1-5 order items per order
        num_items = random.choices([1, 2, 3, 4, 5], weights=[0.5, 0.25, 0.15, 0.07, 0.03])[0]
        order_items = random.choices(products, k=num_items)
        
        # Calculate order totals
        subtotal = sum(item['base_price'] for item in order_items)
        
        # Apply random discount (0-30%)
        discount_pct = random.choices([0, 0.1, 0.2, 0.3], weights=[0.8, 0.1, 0.07, 0.03])[0]
        discount = round(subtotal * discount_pct, 2)
        
        # Calculate shipping cost
        shipping_cost = 0 if subtotal > 50 else round(random.uniform(5, 20), 2)
        
        # Calculate final total
        total = subtotal + shipping_cost - discount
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
            "payment_method": random.choice(["Credit Card", "PayPal", "Bank Transfer", "Cash on Delivery"]),
            "order_status": random.choices(
                ["Completed", "Processing", "Shipped", "Delivered", "Cancelled"],
                weights=[0.6, 0.1, 0.1, 0.15, 0.05]
            )[0]
        }
        
        orders.append(order)
        order_id += 1
    
    return pd.DataFrame(orders)

# Generate and save data
print("Generating synthetic e-commerce data...")
df = generate_orders(100000)  # Generate 100,000 orders

# Save to CSV
output_file = "ecommerce_orders.csv"
df.to_csv(output_file, index=False)
print(f"Data generation complete. Saved to {output_file}")
print(f"Total orders generated: {len(df)}")
print("\nSample data:")
print(df.head(2).transpose())