"""
01_data_generation.py
=====================
Generate realistic e-commerce transaction data for analysis.
Run this script first to create the raw dataset.

Usage: python 01_data_generation.py
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def generate_ecommerce_data(num_transactions=50000, seed=42):
    np.random.seed(seed)
    start_date = datetime(2022, 1, 1)
    end_date = datetime(2023, 12, 31)
    date_range = pd.date_range(start=start_date, end=end_date, freq='D')
    data = {
        'InvoiceNo': [f'INV{i:06d}' for i in range(1, num_transactions + 1)],
        'InvoiceDate': np.random.choice(date_range, num_transactions),
        'StockCode': np.random.choice([f'PROD{i:03d}' for i in range(1, 101)], num_transactions),
        'ProductName': np.random.choice([
            'Wireless Mouse', 'USB Cable', 'Laptop Stand', 'Phone Case',
            'Water Bottle', 'Notebook', 'Desk Lamp', 'Coffee Mug',
            'Backpack', 'Headphones', 'Keyboard', 'Monitor',
            'Tablet', 'Charger', 'Speaker', 'Webcam'
        ], num_transactions),
        'Quantity': np.random.randint(1, 20, num_transactions),
        'UnitPrice': np.random.uniform(5, 500, num_transactions).round(2),
        'CustomerID': np.random.choice([f'CUST{i:05d}' for i in range(1, 5001)], num_transactions),
        'Country': np.random.choice(
            ['United Kingdom', 'Germany', 'France', 'Spain', 'Italy', 'USA', 'Australia'],
            num_transactions, p=[0.30, 0.15, 0.15, 0.10, 0.10, 0.12, 0.08]
        )
    }
    df = pd.DataFrame(data)
    df['Revenue'] = df['Quantity'] * df['UnitPrice']
    product_categories = ['Electronics', 'Clothing', 'Home & Garden', 'Books', 'Sports', 'Beauty', 'Toys']
    df['Category'] = np.random.choice(product_categories, num_transactions, p=[0.20, 0.18, 0.15, 0.12, 0.15, 0.10, 0.10])
    df = df.sort_values('InvoiceDate').reset_index(drop=True)
    df.to_csv('raw_ecommerce_data.csv', index=False)
    print("✅ Data saved to: raw_ecommerce_data.csv")

if __name__ == "__main__":
    generate_ecommerce_data()
