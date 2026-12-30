# Power BI Dashboard Guide

Build a three-page report. Keep slicers synchronized where appropriate.

## Page 1 — Sales Performance
**KPI cards**
- Total Revenue (R$)
- Total Orders
- Average Order Value (R$)
- Total Items

**Visuals**
- Line chart: monthly revenue
- Clustered bar chart: top product categories by revenue
- Column chart: monthly order count
- Slicers: purchase date, product category, customer state

**Questions answered**
- How is revenue trending over time?
- Which categories contribute most to sales?
- Are order volumes moving with revenue?

## Page 2 — Customer Insights
**KPI cards**
- Unique Customers
- Repeat Customers
- Repeat-Customer Share
- Average Review Score

**Visuals**
- Bar chart: RFM segment customer counts
- Bar/donut chart: one-time vs repeat customers
- Column chart: average monetary value by RFM segment
- Table: RFM segment, customer count, average frequency, average spend

**Questions answered**
- How many customers have more than one observed delivered order?
- Which RFM segments are largest?
- Which segments have the highest observed spending?

## Page 3 — Product, Geography & Delivery
**Visuals**
- Bar chart: revenue by customer state
- Map: revenue by customer state (use state-level geography carefully)
- Bar chart: top product categories
- Donut/stacked bar: on-time vs delayed delivered orders
- KPI: average actual delivery days
- Bar chart: review score distribution

**Questions answered**
- Where is revenue concentrated?
- Which categories perform best?
- How often did delivered orders arrive by the estimated date?
- What do review scores look like?

## Design guidance
- Use a consistent two- or three-colour palette.
- Add descriptive titles and units.
- Format revenue as Brazilian Real (R$).
- Use date hierarchy or a dedicated calendar table for time analysis.
- Add report tooltips for definitions.
- Avoid displaying too many visuals on one page.
- Add a small footer: "Source: Olist Brazilian E-Commerce Public Dataset; historical data, 2016–2018."

## Validation
Before publishing, reconcile Power BI KPI totals with Python/SQL for the same filters and order population. Do not compare all-order revenue with delivered-only revenue.
