-- SQL Schema for Automated Financial Operations & Risk Platform (SQLite syntax)

-- Table: invoices (Cleaned and processed)
CREATE TABLE IF NOT EXISTS invoices (
    invoice_id TEXT PRIMARY KEY,
    vendor_name TEXT NOT NULL,
    issue_date TEXT NOT NULL,
    due_date TEXT NOT NULL,
    amount REAL NOT NULL,
    tax_rate REAL,
    payment_status TEXT NOT NULL CHECK(payment_status IN ('Paid', 'Overdue', 'Disputed')),
    days_to_pay INTEGER -- Engineered Feature (due_date - issue_date in days)
);

-- Table: transactions (Cleaned and processed)
CREATE TABLE IF NOT EXISTS transactions (
    transaction_id TEXT PRIMARY KEY,
    invoice_id TEXT,
    payment_gateway TEXT NOT NULL CHECK(payment_gateway IN ('Stripe', 'PayPal', 'Wire Transfer')),
    processing_fee REAL NOT NULL,
    risk_score REAL NOT NULL CHECK(risk_score >= 0.0 AND risk_score <= 1.0),
    net_revenue REAL, -- Engineered Feature (amount - processing_fee)
    FOREIGN KEY (invoice_id) REFERENCES invoices (invoice_id) ON DELETE CASCADE
);

-- Indexing for quick lookups and joins in analytics queries
CREATE INDEX IF NOT EXISTS idx_invoices_vendor ON invoices(vendor_name);
CREATE INDEX IF NOT EXISTS idx_invoices_status ON invoices(payment_status);
CREATE INDEX IF NOT EXISTS idx_transactions_invoice ON transactions(invoice_id);
CREATE INDEX IF NOT EXISTS idx_transactions_risk ON transactions(risk_score);

-- View: Joined dataset for simple Dashboard ingestion
DROP VIEW IF EXISTS view_financial_ops_joined;
CREATE VIEW view_financial_ops_joined AS
SELECT 
    i.invoice_id,
    i.vendor_name,
    i.issue_date,
    i.due_date,
    i.amount,
    i.tax_rate,
    i.payment_status,
    i.days_to_pay,
    t.transaction_id,
    t.payment_gateway,
    t.processing_fee,
    t.risk_score,
    t.net_revenue
FROM invoices i
LEFT JOIN transactions t ON i.invoice_id = t.invoice_id;
