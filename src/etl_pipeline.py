import os
import sqlite3
import pandas as pd

def run_etl():
    """
    ETL Pipeline to clean raw invoices and transactions data, 
    perform feature engineering, and load the results into SQLite.
    """
    print("--- Starting ETL Pipeline ---")
    
    # Paths
    raw_invoices_path = "data/invoices.csv"
    raw_transactions_path = "data/transactions.csv"
    db_path = "financial_ops.db"
    schema_path = "sql/schema.sql"
    
    # ---------------------------------------------------------
    # 1. LOAD RAW DATA
    # ---------------------------------------------------------
    if not os.path.exists(raw_invoices_path) or not os.path.exists(raw_transactions_path):
        raise FileNotFoundError(
            "Raw CSV files not found. Please run the data generation script first!"
        )
        
    print("Loading raw CSV datasets...")
    df_invoices = pd.read_csv(raw_invoices_path)
    df_transactions = pd.read_csv(raw_transactions_path)
    
    print(f"Loaded {len(df_invoices)} invoices and {len(df_transactions)} transactions.")
    
    # ---------------------------------------------------------
    # 2. CLEAN INVOICES
    # ---------------------------------------------------------
    print("Cleaning Invoices dataset...")
    
    # Standardize vendor names
    def standardize_vendor(name):
        if not isinstance(name, str):
            return "Unknown"
        name_clean = name.strip().lower()
        if "stripe" in name_clean:
            return "Stripe"
        elif "paypal" in name_clean:
            return "PayPal"
        elif "amazon web services" in name_clean or "aws" in name_clean:
            return "Amazon Web Services"
        elif "google cloud" in name_clean or "gcp" in name_clean or "google llc" in name_clean:
            return "Google Cloud"
        elif "microsoft" in name_clean or "azure" in name_clean:
            return "Microsoft Azure"
        elif "hubspot" in name_clean:
            return "HubSpot"
        elif "slack" in name_clean:
            return "Slack"
        elif "zoom" in name_clean:
            return "Zoom"
        return name.strip()
        
    original_unique_vendors = df_invoices["vendor_name"].nunique()
    df_invoices["vendor_name"] = df_invoices["vendor_name"].apply(standardize_vendor)
    cleaned_unique_vendors = df_invoices["vendor_name"].nunique()
    print(f" - Standardized vendor names. Reduced unique count from {original_unique_vendors} to {cleaned_unique_vendors}.")
    
    # Fix tax rate anomalies (fill missing values with default rate 0.10)
    missing_tax_count = df_invoices["tax_rate"].isnull().sum()
    df_invoices["tax_rate"] = df_invoices["tax_rate"].fillna(0.10)
    print(f" - Addressed {missing_tax_count} missing tax_rate values (imputed with 10% default).")
    
    # Parse dates and handle date anomalies (due_date < issue_date)
    df_invoices["issue_date"] = pd.to_datetime(df_invoices["issue_date"])
    df_invoices["due_date"] = pd.to_datetime(df_invoices["due_date"])
    
    date_anomalies_mask = df_invoices["due_date"] < df_invoices["issue_date"]
    anomalous_records_count = date_anomalies_mask.sum()
    
    # Drop date anomalies
    df_invoices = df_invoices[~date_anomalies_mask].copy()
    print(f" - Identified and dropped {anomalous_records_count} invoice records with due_date before issue_date.")
    
    # Feature Engineering: days_to_pay
    df_invoices["days_to_pay"] = (df_invoices["due_date"] - df_invoices["issue_date"]).dt.days
    print(" - Engineered feature: days_to_pay calculated.")
    
    # Convert dates back to ISO strings for SQLite storage
    df_invoices["issue_date"] = df_invoices["issue_date"].dt.strftime("%Y-%m-%d")
    df_invoices["due_date"] = df_invoices["due_date"].dt.strftime("%Y-%m-%d")
    
    # ---------------------------------------------------------
    # 3. CLEAN TRANSACTIONS
    # ---------------------------------------------------------
    print("Cleaning and transforming Transactions dataset...")
    
    # Drop transactions that reference dropped invoices (referential integrity)
    valid_invoice_ids = set(df_invoices["invoice_id"])
    original_txn_count = len(df_transactions)
    df_transactions = df_transactions[df_transactions["invoice_id"].isin(valid_invoice_ids)].copy()
    orphaned_txns = original_txn_count - len(df_transactions)
    if orphaned_txns > 0:
        print(f" - Cleaned {orphaned_txns} orphaned transactions due to dropped invoices.")
        
    # Feature Engineering: net_revenue (invoice amount - processing_fee)
    # Merge with invoice amount temporary
    df_temp_merge = pd.merge(
        df_transactions, 
        df_invoices[["invoice_id", "amount"]], 
        on="invoice_id", 
        how="left"
    )
    df_transactions["net_revenue"] = round(df_temp_merge["amount"] - df_temp_merge["processing_fee"], 2)
    print(" - Engineered feature: net_revenue (amount - processing_fee) calculated.")
    
    # ---------------------------------------------------------
    # 4. DATABASE LOAD (SQLite)
    # ---------------------------------------------------------
    print(f"Connecting to database: {db_path}...")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Run schema setup script
    if os.path.exists(schema_path):
        print(f"Applying schema from {schema_path}...")
        with open(schema_path, "r") as f:
            schema_sql = f.read()
            cursor.executescript(schema_sql)
        conn.commit()
    else:
        print("Warning: schema.sql script not found. Proceeding with table auto-generation.")
        
    # Truncate tables to ensure idempotency (clean run every time pipeline is executed)
    print("Truncating existing tables to avoid duplicate entries...")
    cursor.execute("DELETE FROM transactions;")
    cursor.execute("DELETE FROM invoices;")
    conn.commit()
    
    # Ingest dataframes
    print("Loading cleaned datasets into database tables...")
    df_invoices.to_sql("invoices", conn, if_exists="append", index=False)
    df_transactions.to_sql("transactions", conn, if_exists="append", index=False)
    
    # Verify load counts
    invoice_count_db = cursor.execute("SELECT COUNT(*) FROM invoices;").fetchone()[0]
    transaction_count_db = cursor.execute("SELECT COUNT(*) FROM transactions;").fetchone()[0]
    
    print("Ingestion verification:")
    print(f" - Loaded {invoice_count_db} rows into 'invoices' table.")
    print(f" - Loaded {transaction_count_db} rows into 'transactions' table.")
    
    conn.close()
    print("--- ETL Pipeline Completed Successfully ---")

if __name__ == "__main__":
    run_etl()
