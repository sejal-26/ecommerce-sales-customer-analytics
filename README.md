# E-Commerce Sales & Customer Analytics

An end-to-end analytics portfolio project using the **Brazilian E-Commerce Public Dataset by Olist**.

## Business objective
Build a unified view of sales performance and customer purchasing behaviour. The analysis covers revenue, order trends, product categories, customer repeat purchasing, RFM segmentation, geographic performance, delivery efficiency, and review scores.

## Tools
- Python: pandas, numpy, matplotlib, seaborn
- MySQL: relational storage and business queries
- Power BI: interactive dashboard
- Git/GitHub: version control and documentation

## Dataset
Download the Olist dataset from Kaggle:
https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

The dataset contains multiple CSV files. Place the original files in `data/raw/` without renaming them. The project does **not** include the raw dataset. Respect the dataset's CC BY-NC-SA 4.0 license and link to the original source rather than redistributing the files.

Expected CSVs:
- `olist_customers_dataset.csv`
- `olist_orders_dataset.csv`
- `olist_order_items_dataset.csv`
- `olist_order_payments_dataset.csv`
- `olist_order_reviews_dataset.csv`
- `olist_products_dataset.csv`
- `olist_sellers_dataset.csv`
- `olist_geolocation_dataset.csv`
- `product_category_name_translation.csv`

## Project structure
```text
ecommerce-sales-customer-analytics/
├── data/
│   ├── raw/                 # Downloaded source CSVs (not committed)
│   └── processed/           # Generated clean data and analysis outputs
├── reports/
│   ├── figures/             # Generated charts
│   └── business_report.md
├── sql/
│   ├── 01_schema.sql
│   └── 02_business_analysis.sql
├── powerbi/
│   ├── dax_measures.md
│   └── dashboard_guide.md
├── src/
│   └── run_analysis.py
├── notebooks/               # Add exploration notebooks if desired
├── requirements.txt
└── README.md
```

## Setup
### 1. Create and activate a virtual environment (Windows PowerShell)
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Add the dataset
Extract the Kaggle ZIP into `data/raw/`. Confirm that the nine expected CSVs are directly inside that folder.

### 3. Run the complete Python pipeline
From the project root:
```powershell
python src/run_analysis.py
```

The pipeline writes cleaned CSVs and analysis tables to `data/processed/`, plus charts to `reports/figures/`.

### 4. MySQL
Create a database, then run `sql/01_schema.sql`. Import the processed CSVs into the matching tables (or use MySQL Workbench's Table Data Import Wizard). Then run `sql/02_business_analysis.sql`.

The schema uses the six main analytical tables. Geolocation and sellers are included in the source dataset but are not required for the core queries in this starter schema.

### 5. Power BI
Use the processed output CSVs as data sources. Follow `powerbi/dashboard_guide.md` and add measures from `powerbi/dax_measures.md`.

## Key metric definitions
- **Revenue:** Sum of `price` from order items. Freight is excluded. This is merchandise sales value, not profit.
- **Delivered revenue:** Item revenue associated with orders whose status is `delivered`.
- **Orders:** Distinct `order_id`.
- **Customers:** Distinct `customer_unique_id`, not `customer_id`. Olist's `customer_id` is order-specific; `customer_unique_id` identifies the same customer across orders.
- **Average order value (AOV):** Revenue divided by distinct orders, using a clearly stated order population.
- **Repeat-customer share:** Customers with more than one delivered order divided by unique customers with at least one delivered order. This is not a cohort retention rate.
- **Delivery days:** Difference between purchase timestamp and actual customer delivery timestamp.
- **On-time delivery:** Actual delivery timestamp is less than or equal to estimated delivery timestamp.
- **RFM:** Recency is days since last delivered purchase as of one day after the latest delivered purchase; frequency is distinct delivered orders; monetary is item-price spend.

## Important analytical caveats
1. The dataset does not provide product cost or operating expenses, so **profit and margin cannot be calculated**.
2. Orders that are not delivered should not be silently treated as completed sales in delivered-order analyses.
3. The first and last months can be partial observation periods. Avoid interpreting partial-period lows as business collapses.
4. A customer with one observed purchase may have purchased before or after the dataset window; the data only supports behaviour observed in this dataset.
5. Olist's dataset covers a historical period (2016–2018), not current market conditions.
6. Customer-level RFM segments depend on the scoring thresholds. Document the scoring logic and do not imply the labels are universal truths.

## Repository hygiene
Do not commit raw data, processed data, virtual environments, secrets, or local editor files. See `.gitignore`.

## Suggested resume bullet (edit to reflect what you personally completed)
Built an end-to-end e-commerce analytics project using Python, MySQL, and Power BI to analyze sales trends, product performance, repeat purchasing, RFM customer segments, geographic revenue, and delivery efficiency across the Olist dataset.
