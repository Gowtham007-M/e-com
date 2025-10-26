# 02_data_processing.py
import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv
import os

load_dotenv()
engine = create_engine(
    f"postgresql://{os.getenv('DB_USER')}:{os.getenv('DB_PASS')}@"
    f"{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
)

def process():
    df = pd.read_sql('SELECT * FROM raw_transactions', engine)
    df['invoice_date'] = pd.to_datetime(df['invoice_date'])

    # Monthly Revenue
    df['year_month'] = df['invoice_date'].dt.to_period('M')
    monthly = df.groupby('year_month').agg(
        total_revenue=('revenue','sum'),
        avg_transaction_value=('revenue','mean'),
        num_transactions=('invoice_no','count'),
        unique_customers=('customer_id','nunique')
    ).reset_index()

    # FIX 1: Convert Period → string
    monthly['year_month'] = monthly['year_month'].astype(str)  # e.g., '2022-01'

    monthly['date'] = monthly['year_month'].apply(lambda x: pd.Timestamp(f"{x}-01"))
    monthly['mom_growth_percent'] = monthly['total_revenue'].pct_change() * 100
    monthly.to_sql('monthly_revenue', engine, if_exists='replace', index=False)

    # Category Revenue
    cat = df.groupby(['year_month','category']).agg(
        total_revenue=('revenue','sum'), num_orders=('invoice_no','count')
    ).reset_index()
    cat['year_month'] = cat['year_month'].astype(str)  # FIX 2
    cat['date'] = cat['year_month'].apply(lambda x: pd.Timestamp(f"{x}-01"))
    cat.to_sql('category_revenue', engine, if_exists='replace', index=False)

    # Country Revenue
    country = df.groupby('country').agg(
        total_revenue=('revenue','sum'),
        avg_order_value=('revenue','mean'),
        num_orders=('invoice_no','count'),
        unique_customers=('customer_id','nunique')
    ).reset_index()
    country.to_sql('country_revenue', engine, if_exists='replace', index=False)

    # Quarterly
    df['quarter'] = df['invoice_date'].dt.to_period('Q')
    q = df.groupby('quarter').agg(
        total_revenue=('revenue','sum'),
        num_transactions=('invoice_no','count')
    ).reset_index()
    q['quarter'] = q['quarter'].astype(str)  # FIX 3: '2022Q1'
    q['quarter_label'] = q['quarter']
    q.to_sql('quarterly_revenue', engine, if_exists='replace', index=False)

    # Top Products
    top = df.groupby(['stock_code','product_name']).agg(
        total_revenue=('revenue','sum'),
        units_sold=('quantity','sum'),
        num_orders=('invoice_no','count')
    ).reset_index().sort_values('total_revenue',ascending=False).head(20)
    top.to_sql('top_products', engine, if_exists='replace', index=False)

    # Customer Metrics
    cust = df.groupby('customer_id').agg(
        total_spent=('revenue','sum'),
        avg_order_value=('revenue','mean'),
        num_purchases=('invoice_no','count'),
        first_purchase=('invoice_date','min'),
        last_purchase=('invoice_date','max')
    ).reset_index()
    cust['customer_lifetime_days'] = (cust['last_purchase'] - cust['first_purchase']).dt.days
    cust.to_sql('customer_metrics', engine, if_exists='replace', index=False)

    print("All tables saved to PostgreSQL!")
if __name__ == '__main__':
    process()