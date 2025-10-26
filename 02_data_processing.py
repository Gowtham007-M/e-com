"""
02_data_processing.py
=====================
Process and aggregate e-commerce data for monthly revenue analysis.
This script loads raw data and creates aggregated datasets.

Usage: python 02_data_processing.py
"""
import pandas as pd
import numpy as np
from datetime import datetime
import os

def load_raw_data(filename='raw_ecommerce_data.csv'):
    if not os.path.exists(filename):
        raise FileNotFoundError(f"{filename} not found! Please run 01_data_generation.py first.")
    df = pd.read_csv(filename)
    df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
    return df

def calculate_monthly_revenue(df):
    df['YearMonth'] = df['InvoiceDate'].dt.to_period('M')
    monthly_revenue = df.groupby('YearMonth').agg(
        Total_Revenue=('Revenue', 'sum'),
        Avg_Transaction_Value=('Revenue', 'mean'),
        Num_Transactions=('InvoiceNo', 'count'),
        Unique_Customers=('CustomerID', 'nunique')
    ).reset_index()
    monthly_revenue['Date'] = monthly_revenue['YearMonth'].dt.to_timestamp()
    monthly_revenue['MoM_Growth_Percent'] = monthly_revenue['Total_Revenue'].pct_change() * 100
    monthly_revenue.to_csv('monthly_revenue.csv', index=False)
    print("✅ Monthly revenue data saved to monthly_revenue.csv")
    return monthly_revenue


def calculate_category_revenue(df):
    df['YearMonth'] = df['InvoiceDate'].dt.to_period('M')
    category_revenue = df.groupby(['YearMonth', 'Category']).agg({'Revenue': 'sum', 'InvoiceNo': 'count'}).reset_index()
    category_revenue.columns = ['YearMonth', 'Category', 'Total_Revenue', 'Num_Orders']
    category_revenue['Date'] = category_revenue['YearMonth'].dt.to_timestamp()
    return category_revenue

def calculate_country_revenue(df):
    country_revenue = df.groupby('Country').agg(
        Total_Revenue=('Revenue', 'sum'),
        Avg_Order_Value=('Revenue', 'mean'),
        Num_Orders=('InvoiceNo', 'count'),
        Unique_Customers=('CustomerID', 'nunique')
    ).reset_index()
    country_revenue = country_revenue.sort_values('Total_Revenue', ascending=False).reset_index(drop=True)
    country_revenue.to_csv('country_revenue.csv', index=False)
    print("✅ Country revenue data saved to country_revenue.csv")
    return country_revenue


def calculate_quarterly_revenue(df):
    df['Quarter'] = df['InvoiceDate'].dt.to_period('Q')
    quarterly_revenue = df.groupby('Quarter').agg({'Revenue': 'sum', 'InvoiceNo': 'count'}).reset_index()
    quarterly_revenue.columns = ['Quarter', 'Total_Revenue', 'Num_Transactions']
    quarterly_revenue['Quarter_Label'] = quarterly_revenue['Quarter'].astype(str)
    return quarterly_revenue

def calculate_top_products(df, top_n=20):
    top_products = df.groupby(['StockCode', 'ProductName']).agg({'Revenue': 'sum', 'Quantity': 'sum', 'InvoiceNo': 'count'}).reset_index()
    top_products.columns = ['Product_Code', 'Product_Name', 'Total_Revenue', 'Units_Sold', 'Num_Orders']
    top_products = top_products.sort_values('Total_Revenue', ascending=False).head(top_n).reset_index(drop=True)
    return top_products

def calculate_customer_metrics(df):
    customer_metrics = df.groupby('CustomerID').agg(
        Total_Spent=('Revenue', 'sum'),
        Avg_Order_Value=('Revenue', 'mean'),
        Num_Purchases=('InvoiceNo', 'count'),
        First_Purchase=('InvoiceDate', 'min'),
        Last_Purchase=('InvoiceDate', 'max')
    ).reset_index()
    customer_metrics['Customer_Lifetime_Days'] = (customer_metrics['Last_Purchase'] - customer_metrics['First_Purchase']).dt.days
    customer_metrics = customer_metrics.sort_values('Total_Spent', ascending=False).reset_index(drop=True)
    customer_metrics.to_csv('customer_metrics.csv', index=False)
    print(f"✅ Customer metrics saved to customer_metrics.csv")
    return customer_metrics


def save_processed_data(dataframes_dict):
    for name, df in dataframes_dict.items():
        filename = f"{name}.csv"
        df.to_csv(filename, index=False)
        print(f"Saved: {filename} ({len(df)} rows)")

def main():
    df = load_raw_data('raw_ecommerce_data.csv')
    monthly_revenue = calculate_monthly_revenue(df)
    category_revenue = calculate_category_revenue(df)
    country_revenue = calculate_country_revenue(df)
    quarterly_revenue = calculate_quarterly_revenue(df)
    top_products = calculate_top_products(df, top_n=20)
    customer_metrics = calculate_customer_metrics(df)
    processed_data = {
        'monthly_revenue': monthly_revenue,
        'category_revenue': category_revenue,
        'country_revenue': country_revenue,
        'quarterly_revenue': quarterly_revenue,
        'top_products': top_products,
        'customer_metrics': customer_metrics
    }
    save_processed_data(processed_data)
    print("✅ Processing complete! Run 03_streamlit_dashboard.py to visualize.")

if __name__ == "__main__":
    main()
