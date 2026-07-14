# 📊 Retail Sales Analytics Dashboard & Business Insights

**A full-stack data analytics case study** — from raw transactional data to SQL analysis, Python EDA, and an executive BI dashboard — built to answer the seven questions every retail leadership team asks.

> Fictional company: **MetroMart**, a 10-city retail chain in Pakistan · 3 years of data (2022–2024) · 77,703 transactions · 6,000 customers

---

## 🎯 Business Problem

MetroMart's leadership had years of sales data sitting in raw CSV/Excel exports with no repeatable way to answer:
- Which products generate the highest revenue / profit?
- Which cities perform best?
- Which customers spend the most?
- Which months drive the most sales?
- Which categories are underperforming?
- How can we increase profits?

This project builds the analytics pipeline to answer all of them — and turns the answers into concrete business recommendations.

## 🗂️ Repository Structure

```
├── data/
│   ├── metromart_sales_data.csv        # Raw transactional dataset (77.7k rows)
│   ├── metromart_sales_data.xlsx       # Same data, Excel format (for Power BI / Excel)
│   └── insights.json                   # All computed insights, structured for reuse
├── sql/
│   ├── 01_schema_and_load.sql          # Table schema + indexing
│   └── 02_business_insights.sql        # 10 analytical queries answering each business question
├── python/
│   ├── generate_data.py                # Synthetic data generator (seasonality, city/category weighting)
│   └── eda_analysis.py                 # Full EDA — computes insights & saves all charts
├── charts/                             # 10 exported chart images (PNG)
├── dashboard/
│   ├── build_dashboard.py              # Assembles the interactive dashboard
│   └── dashboard.html                  # ⭐ Standalone interactive dashboard (Plotly.js, filterable)
├── docs/
│   ├── MetroMart_Case_Study.docx       # ⭐ Full case study report (exec summary → recommendations)
│   └── PowerBI_Build_Guide.md          # Step-by-step Power BI model + DAX measures
└── README.md
```

## 🛠️ Tech Stack

| Layer | Tools |
|---|---|
| Data modeling | SQL (PostgreSQL syntax) — star schema, window functions |
| Analysis | Python — Pandas, NumPy |
| Visualization | Matplotlib, Seaborn, Plotly.js |
| Dashboarding | Power BI (DAX time intelligence) + standalone HTML/JS dashboard |
| Source data | Excel / CSV |

## 🔑 Headline Findings

- **Electronics drives 69% of revenue but only a 13.3% margin** — a revenue-rich, margin-thin flagship category.
- **Beauty & Personal Care has the best margin (42.6%)** but just 2.6% of revenue — the clearest growth opportunity in the portfolio.
- **Karachi + Lahore = 43% of national revenue**; margin is consistent (18–18.5%) across all 10 cities — the opportunity is category mix, not geography.
- **Discounting quietly erodes margin**: average margin falls from 28.5% (0% discount) to 10.5% (20% discount) with no corresponding volume lift.
- **Revenue grew ~15.3% per year** (2022 → 2024), with Friday/Saturday and Ramadan/Eid + year-end seasonal peaks.

Full analysis, charts, and strategic recommendations are in [`docs/MetroMart_Case_Study.docx`](docs/MetroMart_Case_Study.docx).

## 🖥️ How to Run

**SQL analysis:**
```bash
psql -d your_db -f sql/01_schema_and_load.sql
psql -d your_db -f sql/02_business_insights.sql
```

**Python EDA:**
```bash
pip install pandas numpy matplotlib seaborn openpyxl
python python/generate_data.py     # regenerate the dataset (optional, already included)
python python/eda_analysis.py      # runs full analysis, saves charts + insights.json
```

**Dashboard:**
Just open `dashboard/dashboard.html` in any browser — no server or install needed. Filter by Year, City, Category, and Customer Segment.

**Power BI:**
Follow [`docs/PowerBI_Build_Guide.md`](docs/PowerBI_Build_Guide.md) using `data/metromart_sales_data.xlsx` as the source.

## 📌 Note on the Data

The dataset is **synthetically generated** (see `python/generate_data.py`) with realistic seasonality, city/category weighting, and margin structures — built specifically for this portfolio project since real MetroMart transactional data does not exist. All analysis techniques, SQL, and DAX shown here apply identically to a real production dataset.

---
*Built as a data analytics portfolio project.*
