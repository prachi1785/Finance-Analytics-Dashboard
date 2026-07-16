# Automated Financial Operations & Risk Platform (Phase 1)

This repository implements the first phase of an end-to-end Automated Financial Operations & Risk Platform. It is designed to demonstrate Data Engineering capabilities including mock data generation, data standardization, anomaly handling, feature engineering, and high-fidelity interactive dashboard visualizations.

---

## 🛠️ Tech Stack

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Pandas](https://img.shields.io/badge/pandas-%23150458.svg?style=for-the-badge&logo=pandas&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-07405E?style=for-the-badge&logo=sqlite&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)
![Git](https://img.shields.io/badge/Git-F05032?style=for-the-badge&logo=git&logoColor=white)
![GitHub](https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white)

---

## Project Structure

```text
Automated Invoice & Revenue Operations Dashboard/
├── data/
│   ├── invoices.csv          # Raw Mock Invoices CSV
│   └── transactions.csv      # Raw Mock Transactions CSV
├── sql/
│   └── schema.sql            # SQLite Schema and Analytical Views script
├── src/
│   ├── generate_data.py      # Synthesizes datasets using Faker and NumPy
│   ├── etl_pipeline.py       # Cleans/transforms CSVs and loads SQLite
│   └── app.py                # Premium Streamlit Dashboard application
├── requirements.txt          # Python packages list
└── README.md                 # Project guide (this file)
```

---

## Core Features & Pipeline Flow

1. **Mock Data Generation (`src/generate_data.py`)**:
   - Generates 5,000 synthetic invoices and 5,000 transaction events linking to those invoices.
   - Intentionally injects standard data quality anomalies (messy vendor duplicates e.g., `Stripe Inc`, `Stripe`, `stripe_corp`; negative days sales terms; and missing fields) to emulate real-world business data conditions.

2. **ETL Pipeline (`src/etl_pipeline.py`)**:
   - **Extracts** raw invoices and transactions CSV data from the `data/` directory.
   - **Transforms** data using `pandas`:
     - Normalizes messy vendor naming variations to clean distinct vendor entities.
     - Imputes missing tax rates with a corporate fallback rate (10%).
     - Discards bad time records (where invoice due date precedes issue date).
     - Engineers metrics: `days_to_pay` (average collection latency) and `net_revenue` (transaction sum minus transaction gateway processing fees).
   - **Loads** the clean relations into standard relational tables in a local `financial_ops.db` file. The ingestion sets up constraints, builds indices for query speed, and sets up a combined view `view_financial_ops_joined` optimized for dashboards.

3. **Streamlit Analytics Dashboard (`src/app.py`)**:
   - Loads cleaned and engineered records directly from the SQLite analytical view.
   - Styled with a light layout incorporating Deep Purple accents, Pastel Blue indicators, and Soft Pink alerting thresholds.
   - Displays vital operational KPIs including **Days Sales Outstanding (DSO)** and **Revenue at Risk**.
   - Filters interactive transaction profiles dynamically using a **Risk Score** threshold slider.

---

## Installation & Running the Project

### 1. Pre-requisites
Ensure you have Python 3.8+ installed on your system.

### 2. Install Dependencies
Open your terminal inside the project root folder and execute:
```bash
pip install -r requirements.txt
```

### 3. Generate Mock Datasets
Generate raw, messy data representing mock historical sales:
```bash
python src/generate_data.py
```
This writes `invoices.csv` and `transactions.csv` directly into the `data/` folder.

### 4. Execute the ETL Pipeline
Process, clean, engineer features, and ingest the records into SQLite:
```bash
python src/etl_pipeline.py
```
This builds and populates `financial_ops.db`.

### 5. Launch the Dashboard
Run the Streamlit application to explore the operations platform interface:
```bash
streamlit run src/app.py
```
A browser tab will automatically open at `http://localhost:8501`.
