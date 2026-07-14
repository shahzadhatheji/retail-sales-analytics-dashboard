# Power BI Build Guide — MetroMart Retail Sales Analytics

This guide walks you through turning `metromart_sales_data.xlsx` (or the `.csv` version) into a
polished, interactive Power BI report. Follow it top to bottom — it mirrors how a real BI analyst
scopes, models, and ships a dashboard.

---

## 1. Get Data & Shape (Power Query)

1. **Home → Get Data → Excel Workbook** → select `metromart_sales_data.xlsx`.
2. In Power Query Editor, verify / fix these column types:
   - `OrderDate` → Date
   - `Sales`, `Cost`, `Profit`, `UnitPrice`, `GrossSales` → Fixed Decimal Number
   - `Quantity`, `Age`, `Year`, `Month`, `Quarter` → Whole Number
   - `DiscountPct`, `ProfitMarginPct` → Percentage / Decimal
3. Rename the query to `Sales`.
4. Create a **Calendar / Date dimension table** (best practice — never rely on a fact table's own
   date column for time intelligence):
   - **Home → New Source → Blank Query** → paste in Advanced Editor:
     ```
     let
         StartDate = #date(2022,1,1),
         EndDate = #date(2024,12,31),
         DayCount = Duration.Days(EndDate - StartDate) + 1,
         DateList = List.Dates(StartDate, DayCount, #duration(1,0,0,0)),
         ToTable = Table.FromList(DateList, Splitter.SplitByNothing(), {"Date"}),
         AddYear = Table.AddColumn(ToTable, "Year", each Date.Year([Date])),
         AddMonth = Table.AddColumn(AddYear, "MonthNum", each Date.Month([Date])),
         AddMonthName = Table.AddColumn(AddMonth, "MonthName", each Date.ToText([Date],"MMM")),
         AddQuarter = Table.AddColumn(AddMonthName, "Quarter", each "Q" & Text.From(Date.QuarterOfYear([Date]))),
         AddDOW = Table.AddColumn(AddQuarter, "DayOfWeek", each Date.ToText([Date],"dddd"))
     in
         AddDOW
     ```
   - Rename this query `Calendar`.
5. **Close & Apply.**

## 2. Data Model (Star Schema)

- Go to **Model view**.
- Drag `OrderDate` (Sales table) → `Date` (Calendar table) to create the relationship.
  Set cardinality: **Many-to-One**, single direction (Calendar filters Sales).
- Optional dimension tables for cleaner slicers: right-click `Sales` → **Reference** → dedupe on
  `City`/`Region`, `Category`/`SubCategory`, `CustomerSegment` if you want a fully normalized
  model. For a portfolio project, keeping `Sales` flat + a `Calendar` table is perfectly
  acceptable and easier to explain in an interview.

## 3. Core DAX Measures

Create a dedicated measures table (**Modeling → New Table** → `Measures = {}`) and add these:

```DAX
Total Revenue = SUM(Sales[Sales])

Total Profit = SUM(Sales[Profit])

Total Orders = COUNTROWS(Sales)

Profit Margin % = DIVIDE([Total Profit], [Total Revenue], 0)

Avg Order Value = DIVIDE([Total Revenue], [Total Orders], 0)

Unique Customers = DISTINCTCOUNT(Sales[CustomerID])

Revenue per Customer = DIVIDE([Total Revenue], [Unique Customers], 0)

-- Time intelligence (requires the Calendar table marked as a Date table:
-- Model view → select Calendar → Table tools → Mark as Date Table → Date column)

Revenue PY = CALCULATE([Total Revenue], SAMEPERIODLASTYEAR(Calendar[Date]))

Revenue YoY % = DIVIDE([Total Revenue] - [Revenue PY], [Revenue PY], 0)

Revenue MTD = TOTALMTD([Total Revenue], Calendar[Date])

Revenue Rolling 3M = 
CALCULATE(
    [Total Revenue],
    DATESINPERIOD(Calendar[Date], MAX(Calendar[Date]), -3, MONTH)
)

-- Ranking measures for "top N" visuals
Product Revenue Rank = 
RANKX(ALL(Sales[SubCategory]), [Total Revenue], , DESC)

Is Top 10 Product = IF([Product Revenue Rank] <= 10, 1, 0)

-- Underperformer flag (Q6 business question)
Category Margin % = 
VAR CatRevenue = CALCULATE([Total Revenue], ALLEXCEPT(Sales, Sales[Category]))
VAR CatProfit  = CALCULATE([Total Profit],  ALLEXCEPT(Sales, Sales[Category]))
RETURN DIVIDE(CatProfit, CatRevenue, 0)
```

## 4. Report Pages & Visuals

**Page 1 — Executive Overview**
- Card visuals (top row): Total Revenue, Total Profit, Profit Margin %, Total Orders,
  Unique Customers, Avg Order Value.
- Line chart: `Total Revenue` and `Total Profit` by `Calendar[Date]` (month-level) — set the X-axis
  to `Calendar[MonthName]`/`Year` hierarchy so users can drill down.
- Clustered bar: `Total Revenue` by `Category`, sorted descending.
- Donut chart: `Total Revenue` by `CustomerSegment`.
- Map visual (if using Power BI's built-in Map or Azure Maps): `Total Revenue` by `City`
  (Power BI can geocode Pakistani city names automatically; if geocoding is inconsistent, use a
  Filled Map with a manual City→Lat/Long table, or a bar chart instead).

**Page 2 — Product & Category Deep Dive**
- Table/Matrix: `Category`, `SubCategory`, `Total Revenue`, `Total Profit`, `Profit Margin %` —
  conditional formatting (data bars) on Revenue and Margin.
- Bar chart: Top 10 sub-categories by `Total Revenue` (filter using `Is Top 10 Product`).
- Scatter chart: X = `Total Revenue`, Y = `Profit Margin %`, size = `Total Orders`, per
  `SubCategory` — this single visual answers "which products are underperforming" at a glance
  (bottom-left quadrant = low revenue AND low margin = candidates to discontinue/re-price).

**Page 3 — Geography & Customers**
- Bar chart: `Total Revenue` and `Total Profit` by `City`.
- Table: Top 20 customers by lifetime spend (`CustomerName`, `City`, `CustomerSegment`,
  `Total Orders`, `Total Revenue`).
- Slicers: `Year`, `Region`, `CustomerSegment`.

**Page 4 — Trends & Seasonality**
- Line chart: Revenue by `MonthName` across years (small multiples by `Year`) to visualize
  seasonality (Ramadan/Eid uplift in spring, year-end uplift in Nov–Dec).
- Column chart: Revenue by `DayOfWeek`.
- KPI visual: `Revenue YoY %`.

## 5. Slicers & Interactivity (apply to every page via a Sync Slicers pane)
- `Calendar[Year]`, `City`, `Category`, `CustomerSegment`, `PaymentMethod`.
- Add a **bookmark** for "Reset Filters".

## 6. Formatting Checklist
- Consistent theme: import a custom theme JSON (navy/teal palette to match the brand) via
  **View → Themes → Browse for themes**.
- Number formatting: currency as `Rs #,##0,,"M"` for millions where relevant.
- Tooltips: enable report-page tooltips showing a mini trend line on hover over category/city bars.
- Add a title, subtitle, and a "last refreshed" text box driven by a measure:
  `"Last Refreshed: " & FORMAT(NOW(), "DD MMM YYYY")`.

## 7. Publish & Share
- **Publish** to a Power BI Service workspace.
- Set up a **scheduled refresh** if the source were a live database instead of a static file.
- Use **Row-Level Security (RLS)** if regional managers should only see their own city's data —
  create a role filtering `Sales[City] = USERPRINCIPALNAME()` mapped via a City-to-Email table.

---

### Why this structure works in an interview
This mirrors a real BI delivery: a clean star schema, DAX time intelligence instead of hardcoded
filters, a ranking/quadrant visual that directly answers a business question instead of just
showing a bar chart, and RLS awareness — all things a hiring manager will probe for beyond "I made
some charts."
