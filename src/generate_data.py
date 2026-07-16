import os
import random
import uuid
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from faker import Faker

def generate_mock_data(num_records=5000, seed=42):
    """
    Generates realistic, messy financial datasets (Invoices & Transactions) 
    for demonstrating ETL and analytical capabilities.
    """
    # Set seeds for reproducibility
    Faker.seed(seed)
    np.random.seed(seed)
    random.seed(seed)
    
    fake = Faker()
    
    # ---------------------------------------------------------
    # 1. SETUP VENDORS & GATEWAYS
    # ---------------------------------------------------------
    # We include messy duplicate variations for cleaning demonstration
    vendor_pool = [
        # Stripe variations
        "Stripe", "Stripe Inc", "stripe_corp", "Stripe, Inc.",
        # PayPal variations
        "PayPal", "PayPal Ltd.", "paypal_inc", "PayPal Corp",
        # AWS variations
        "Amazon Web Services", "AWS", "amazon web services", "AWS Inc.",
        # Standard vendors
        "Google Cloud", "GCP", "Google LLC",
        "Microsoft", "Azure Corp", "Microsoft Azure",
        "HubSpot", "HubSpot Inc.",
        "Slack Technologies", "Slack",
        "Zoom Video Communications", "Zoom"
    ]
    
    gateways = ["Stripe", "PayPal", "Wire Transfer"]
    statuses = ["Paid", "Overdue", "Disputed"]
    # Probability weights for status
    status_weights = [0.70, 0.20, 0.10]
    
    # ---------------------------------------------------------
    # 2. GENERATE INVOICES DATASET
    # ---------------------------------------------------------
    print(f"Generating {num_records} Invoices...")
    invoice_ids = [f"INV-{2025 + i % 2}-{100000 + i}" for i in range(num_records)]
    
    invoices = []
    start_date = datetime(2025, 1, 1)
    
    for i in range(num_records):
        inv_id = invoice_ids[i]
        vendor = random.choice(vendor_pool)
        
        # Issue Date
        issue_date = fake.date_between_dates(date_start=start_date, date_end=datetime(2026, 6, 30))
        
        # Due Date: Standard is issue_date + random days between 15 and 45
        days_to_due = random.randint(15, 45)
        due_date = issue_date + timedelta(days=days_to_due)
        
        # Inject Anomaly: ~2% records have due_date BEFORE issue_date
        if random.random() < 0.02:
            due_date = issue_date - timedelta(days=random.randint(1, 15))
            
        # Amount: Random float between $50 and $30,000
        amount = round(float(np.random.exponential(scale=3000) + 50), 2)
        
        # Tax Rate: Standard rates (0.05, 0.08, 0.15, 0.20)
        tax_rate = random.choice([0.05, 0.08, 0.15, 0.20])
        
        # Inject Anomaly: ~3% records have missing tax_rate
        if random.random() < 0.03:
            tax_rate = np.nan
            
        # Payment Status
        status = np.random.choice(statuses, p=status_weights)
        
        invoices.append({
            "invoice_id": inv_id,
            "vendor_name": vendor,
            "issue_date": issue_date.strftime("%Y-%m-%d"),
            "due_date": due_date.strftime("%Y-%m-%d"),
            "amount": amount,
            "tax_rate": tax_rate,
            "payment_status": status
        })
        
    df_invoices = pd.DataFrame(invoices)
    
    # ---------------------------------------------------------
    # 3. GENERATE TRANSACTIONS DATASET
    # ---------------------------------------------------------
    print(f"Generating {num_records} Transactions...")
    transactions = []
    
    # We will randomly distribute transactions to invoices.
    # To demonstrate relational joins, some invoices will have no transactions (unpaid),
    # some will have 1, and some might have multiple payment attempts.
    
    invoice_lookup = df_invoices.set_index("invoice_id").to_dict(orient="index")
    
    for i in range(num_records):
        txn_id = f"TXN-{uuid.uuid4().hex[:8].upper()}"
        
        # Select a random invoice
        ref_invoice_id = random.choice(invoice_ids)
        ref_invoice = invoice_lookup[ref_invoice_id]
        
        # Determine gateway
        gateway = random.choice(gateways)
        
        # Processing Fee: standard percentage (1.5% to 4%) + flat $0.30
        fee_pct = random.uniform(0.015, 0.04)
        processing_fee = round((ref_invoice["amount"] * fee_pct) + 0.30, 2)
        
        # Ensure fee is not higher than transaction amount
        if processing_fee > ref_invoice["amount"]:
            processing_fee = round(ref_invoice["amount"] * 0.05, 2)
            
        # Risk Score: float between 0.0 and 1.0.
        # Skew risk score based on status to make analysis meaningful.
        status = ref_invoice["payment_status"]
        if status == "Disputed":
            # Disputed invoices should have higher average risk scores
            risk_score = round(float(np.random.beta(a=5, b=2)), 3)
        elif status == "Overdue":
            # Overdue has moderately higher risk
            risk_score = round(float(np.random.beta(a=3, b=3)), 3)
        else:
            # Paid invoices have lower risk
            risk_score = round(float(np.random.beta(a=2, b=6)), 3)
            
        transactions.append({
            "transaction_id": txn_id,
            "invoice_id": ref_invoice_id,
            "payment_gateway": gateway,
            "processing_fee": processing_fee,
            "risk_score": risk_score
        })
        
    df_transactions = pd.DataFrame(transactions)
    
    # Create target directories
    os.makedirs("data", exist_ok=True)
    
    # Save datasets
    invoices_path = "data/invoices.csv"
    transactions_path = "data/transactions.csv"
    
    df_invoices.to_csv(invoices_path, index=False)
    df_transactions.to_csv(transactions_path, index=False)
    
    print(f"Data Generation Successful!")
    print(f" - Invoices saved to {invoices_path} ({len(df_invoices)} rows)")
    print(f" - Transactions saved to {transactions_path} ({len(df_transactions)} rows)")

if __name__ == "__main__":
    generate_mock_data()
