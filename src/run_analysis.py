from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"
FIG = ROOT / "reports" / "figures"

FILES = {
    "customers": "olist_customers_dataset.csv",
    "orders": "olist_orders_dataset.csv",
    "items": "olist_order_items_dataset.csv",
    "payments": "olist_order_payments_dataset.csv",
    "reviews": "olist_order_reviews_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "geolocation": "olist_geolocation_dataset.csv",
    "category_translation": "product_category_name_translation.csv",
}

DATE_COLUMNS = {
    "orders": [
        "order_purchase_timestamp", "order_approved_at",
        "order_delivered_carrier_date", "order_delivered_customer_date",
        "order_estimated_delivery_date"
    ],
    "items": ["shipping_limit_date"],
    "reviews": ["review_creation_date", "review_answer_timestamp"],
}

def load_data():
    missing = [name for name in FILES.values() if not (RAW / name).exists()]
    if missing:
        raise FileNotFoundError(
            "Missing source CSV(s) in data/raw/: " + ", ".join(missing)
        )
    data = {
        key: pd.read_csv(RAW / filename)
        for key, filename in FILES.items()
    }
    for table, cols in DATE_COLUMNS.items():
        for col in cols:
            if col in data[table].columns:
                data[table][col] = pd.to_datetime(data[table][col], errors="coerce")
    return data

def save_csv(df, filename):
    df.to_csv(OUT / filename, index=False)

def make_figures(monthly, categories, states, segments, delivery_status):
    sns.set_theme(style="whitegrid")
    if not monthly.empty:
        plt.figure(figsize=(12, 5))
        plt.plot(monthly["order_month"], monthly["monthly_revenue"], marker="o")
        plt.title("Monthly Delivered Revenue")
        plt.xlabel("Purchase month")
        plt.ylabel("Revenue (R$)")
        plt.xticks(rotation=45, ha="right")
        plt.tight_layout()
        plt.savefig(FIG / "monthly_revenue.png", dpi=160)
        plt.close()

    if not categories.empty:
        top = categories.head(10).sort_values("total_revenue")
        plt.figure(figsize=(10, 6))
        sns.barplot(data=top, x="total_revenue", y="product_category_name")
        plt.title("Top 10 Product Categories by Delivered Revenue")
        plt.xlabel("Revenue (R$)")
        plt.ylabel("Product category")
        plt.tight_layout()
        plt.savefig(FIG / "top_categories.png", dpi=160)
        plt.close()

    if not states.empty:
        top = states.head(10).sort_values("total_revenue")
        plt.figure(figsize=(10, 6))
        sns.barplot(data=top, x="total_revenue", y="customer_state")
        plt.title("Top 10 States by Delivered Revenue")
        plt.xlabel("Revenue (R$)")
        plt.ylabel("Customer state")
        plt.tight_layout()
        plt.savefig(FIG / "top_states.png", dpi=160)
        plt.close()

    if not segments.empty:
        plot_data = segments.sort_values("total_customers")
        plt.figure(figsize=(10, 6))
        sns.barplot(data=plot_data, x="total_customers", y="Customer_Segment")
        plt.title("RFM Customer Segment Distribution")
        plt.xlabel("Customers")
        plt.ylabel("Segment")
        plt.tight_layout()
        plt.savefig(FIG / "rfm_segments.png", dpi=160)
        plt.close()

    if not delivery_status.empty:
        plt.figure(figsize=(7, 5))
        order = ["On Time", "Delayed"]
        sns.countplot(data=delivery_status, x="delivery_status", order=order)
        plt.title("Delivered Orders: On-Time vs Delayed")
        plt.xlabel("Delivery status")
        plt.ylabel("Number of orders")
        plt.tight_layout()
        plt.savefig(FIG / "delivery_status.png", dpi=160)
        plt.close()

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    FIG.mkdir(parents=True, exist_ok=True)
    data = load_data()

    customers = data["customers"].copy()
    orders = data["orders"].copy()
    items = data["items"].copy()
    products = data["products"].copy()
    reviews = data["reviews"].copy()

    # Cleaning: preserve valid records; avoid inventing missing values.
    if "product_category_name" in products:
        products["product_category_name"] = products["product_category_name"].fillna("Unknown")
    for col in ["review_comment_title", "review_comment_message"]:
        if col in reviews:
            reviews[col] = reviews[col].fillna("")

    for name, df in [
        ("customers_clean.csv", customers),
        ("orders_clean.csv", orders),
        ("order_items_clean.csv", items),
        ("products_clean.csv", products),
        ("payments_clean.csv", data["payments"]),
        ("reviews_clean.csv", reviews),
    ]:
        save_csv(df, name)

    delivered = orders.loc[orders["order_status"].eq("delivered")].copy()
    delivered = delivered.dropna(subset=[
        "order_purchase_timestamp", "order_delivered_customer_date",
        "order_estimated_delivery_date"
    ])

    # Sales fact table: one row per order item, linked only to delivered orders.
    sales = items.merge(
        delivered[["order_id", "customer_id", "order_purchase_timestamp"]],
        on="order_id", how="inner", validate="many_to_one"
    )
    sales["order_month"] = sales["order_purchase_timestamp"].dt.to_period("M").astype(str)

    overall = pd.DataFrame([{
        "delivered_revenue": sales["price"].sum(),
        "delivered_orders": sales["order_id"].nunique(),
        "delivered_items": len(sales),
        "average_order_value": sales["price"].sum() / sales["order_id"].nunique()
    }])
    save_csv(overall, "overall_sales_kpis.csv")

    monthly = sales.groupby("order_month", as_index=False).agg(
        monthly_revenue=("price", "sum"),
        total_orders=("order_id", "nunique"),
        total_items=("order_item_id", "count")
    )
    save_csv(monthly, "monthly_sales_analysis.csv")

    # Product category analysis
    category_sales = sales.merge(
        products[["product_id", "product_category_name"]],
        on="product_id", how="left", validate="many_to_one"
    )
    categories = category_sales.groupby("product_category_name", dropna=False).agg(
        total_revenue=("price", "sum"),
        total_orders=("order_id", "nunique"),
        total_items=("order_id", "size")
    ).reset_index().sort_values("total_revenue", ascending=False)
    categories["revenue_percentage"] = categories["total_revenue"] / categories["total_revenue"].sum() * 100
    save_csv(categories, "category_performance.csv")

    # Customer behaviour and RFM
    customer_orders = delivered.merge(
        customers[["customer_id", "customer_unique_id", "customer_state"]],
        on="customer_id", how="left", validate="many_to_one"
    )
    frequency = customer_orders.groupby("customer_unique_id", as_index=False).agg(
        total_orders=("order_id", "nunique")
    )
    repeat_summary = pd.DataFrame([{
        "unique_customers": frequency["customer_unique_id"].nunique(),
        "one_time_customers": int((frequency["total_orders"] == 1).sum()),
        "repeat_customers": int((frequency["total_orders"] > 1).sum()),
        "repeat_customer_share_pct": float((frequency["total_orders"] > 1).mean() * 100)
    }])
    save_csv(repeat_summary, "repeat_customer_summary.csv")

    customer_spend = customer_orders[["order_id", "customer_unique_id", "order_purchase_timestamp"]].merge(
        items[["order_id", "price"]], on="order_id", how="inner", validate="one_to_many"
    )
    snapshot_date = delivered["order_purchase_timestamp"].max() + pd.Timedelta(days=1)
    rfm = customer_spend.groupby("customer_unique_id").agg(
        recency=("order_purchase_timestamp", lambda x: (snapshot_date - x.max()).days),
        frequency=("order_id", "nunique"),
        monetary=("price", "sum")
    ).reset_index()

    # Quantile-based R and M; F uses explicit thresholds to avoid splitting tied one-order customers.
    rfm["R_score"] = pd.qcut(
        rfm["recency"].rank(method="first"), 5, labels=[5, 4, 3, 2, 1]
    ).astype(int)
    rfm["M_score"] = pd.qcut(
        rfm["monetary"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]
    ).astype(int)
    rfm["F_score"] = np.select(
        [rfm["frequency"].eq(1), rfm["frequency"].eq(2),
         rfm["frequency"].eq(3), rfm["frequency"].ge(4)],
        [1, 3, 4, 5], default=1
    ).astype(int)
    rfm["RFM_score"] = (
        rfm["R_score"].astype(str) + rfm["F_score"].astype(str) + rfm["M_score"].astype(str)
    )

    def segment(row):
        if row.R_score >= 4 and row.F_score >= 4:
            return "Champions"
        if row.F_score >= 4:
            return "Loyal Customers"
        if row.R_score >= 4 and row.F_score >= 2:
            return "Potential Loyalists"
        if row.R_score <= 2 and row.F_score >= 3:
            return "At Risk"
        if row.R_score <= 2 and row.F_score <= 2:
            return "Lost Customers"
        if row.M_score >= 4:
            return "Big Spenders"
        return "Regular Customers"

    rfm["Customer_Segment"] = rfm.apply(segment, axis=1)
    save_csv(rfm, "rfm_customer_segments.csv")

    segments = rfm.groupby("Customer_Segment", as_index=False).agg(
        total_customers=("customer_unique_id", "count"),
        average_spending=("monetary", "mean"),
        average_frequency=("frequency", "mean")
    )
    segments["customer_percentage"] = segments["total_customers"] / len(rfm) * 100
    segments = segments.sort_values("total_customers", ascending=False)
    save_csv(segments, "rfm_segment_summary.csv")

    # Geographic analysis: unique customers use customer_unique_id.
    geo = sales.merge(
        customers[["customer_id", "customer_unique_id", "customer_state"]],
        on="customer_id", how="left", validate="many_to_one"
    )
    states = geo.groupby("customer_state", as_index=False).agg(
        total_revenue=("price", "sum"),
        total_orders=("order_id", "nunique"),
        total_customers=("customer_unique_id", "nunique")
    ).sort_values("total_revenue", ascending=False)
    states["revenue_percentage"] = states["total_revenue"] / states["total_revenue"].sum() * 100
    save_csv(states, "state_sales_analysis.csv")

    # Delivery performance: calculate only where actual and estimated dates exist.
    delivery = delivered.copy()
    delivery["delivery_days"] = (
        delivery["order_delivered_customer_date"] - delivery["order_purchase_timestamp"]
    ).dt.total_seconds() / 86400
    delivery["estimated_delivery_days"] = (
        delivery["order_estimated_delivery_date"] - delivery["order_purchase_timestamp"]
    ).dt.total_seconds() / 86400
    delivery["delivery_status"] = np.where(
        delivery["order_delivered_customer_date"] <= delivery["order_estimated_delivery_date"],
        "On Time", "Delayed"
    )
    delivery_summary = delivery.groupby("delivery_status", as_index=False).agg(
        total_orders=("order_id", "nunique"),
        average_delivery_days=("delivery_days", "mean")
    )
    delivery_summary["percentage"] = delivery_summary["total_orders"] / delivery["order_id"].nunique() * 100
    save_csv(delivery, "delivery_order_level.csv")
    save_csv(delivery_summary, "delivery_performance_summary.csv")

    # Review scores
    review_summary = reviews.groupby("review_score", as_index=False).agg(
        review_count=("review_id", "count")
    ).sort_values("review_score")
    review_summary["review_percentage"] = review_summary["review_count"] / review_summary["review_count"].sum() * 100
    save_csv(review_summary, "review_score_summary.csv")

    make_figures(monthly, categories, states, segments, delivery)
    print("Analysis completed.")
    print("\nOverall sales KPIs:\n", overall.to_string(index=False))
    print("\nRepeat customer summary:\n", repeat_summary.to_string(index=False))
    print("\nTop 10 states:\n", states.head(10).to_string(index=False))
    print("\nDelivery summary:\n", delivery_summary.to_string(index=False))
    print(f"\nOutputs saved to: {OUT}")
    print(f"Charts saved to: {FIG}")

if __name__ == "__main__":
    main()
