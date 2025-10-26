# 01_data_generation.py
import pandas as pd, numpy as np
from datetime import datetime
from sqlalchemy import create_engine
from dotenv import load_dotenv
import os

load_dotenv()

engine = create_engine(
    f"postgresql://{os.getenv('DB_USER')}:{os.getenv('DB_PASS')}@"
    f"{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
)

def generate():
    np.random.seed(42)
    start = datetime(2022,1,1); end = datetime(2023,12,31)
    dates = pd.date_range(start, end, freq='D')

    df = pd.DataFrame({
        'invoice_no'  : [f'INV{i:06d}' for i in range(1,50001)],
        'invoice_date': np.random.choice(dates, 50000),
        'stock_code'  : np.random.choice([f'PROD{i:03d}' for i in range(1,101)], 50000),
        'product_name': np.random.choice([
            'Wireless Mouse','USB Cable','Laptop Stand','Phone Case',
            'Water Bottle','Notebook','Desk Lamp','Coffee Mug',
            'Backpack','Headphones','Keyboard','Monitor',
            'Tablet','Charger','Speaker','Webcam'], 50000),
        'quantity'    : np.random.randint(1,20,50000),
        'unit_price'  : np.random.uniform(5,500,50000).round(2),
        'customer_id' : np.random.choice([f'CUST{i:05d}' for i in range(1,5001)],50000),
        'country'     : np.random.choice(
            ['United Kingdom','Germany','France','Spain','Italy','USA','Australia'],
            50000, p=[0.30,0.15,0.15,0.10,0.10,0.12,0.08])
    })
    df['revenue'] = df['quantity'] * df['unit_price']
    df['category'] = np.random.choice(
        ['Electronics','Clothing','Home & Garden','Books','Sports','Beauty','Toys'],
        50000, p=[0.20,0.18,0.15,0.12,0.15,0.10,0.10])

    df.to_sql('raw_transactions', engine, if_exists='replace', index=False, method='multi')
    print("raw_transactions → PostgreSQL")

if __name__ == '__main__':
    generate()