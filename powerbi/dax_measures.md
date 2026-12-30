# Power BI DAX Measures

Assumed model tables:
- `orders`
- `order_items`
- `customers`
- `products`
- `rfm_customer_segments` (optional imported Python output)
- `delivery_order_level` (optional imported Python output)

Create relationships:
- customers[customer_id] 1 -> many orders[customer_id]
- orders[order_id] 1 -> many order_items[order_id]
- products[product_id] 1 -> many order_items[product_id]

Use single-direction filtering from dimensions to facts where possible. Ensure the model does not create ambiguous paths.

## Core measures

```dax
Total Revenue =
CALCULATE(
    SUM(order_items[price]),
    orders[order_status] = "delivered"
)
```

```dax
Total Orders =
CALCULATE(
    DISTINCTCOUNT(orders[order_id]),
    orders[order_status] = "delivered"
)
```

```dax
Total Items =
CALCULATE(
    COUNTROWS(order_items),
    orders[order_status] = "delivered"
)
```

```dax
Average Order Value =
DIVIDE([Total Revenue], [Total Orders], 0)
```

```dax
Unique Customers =
CALCULATE(
    DISTINCTCOUNT(customers[customer_unique_id]),
    orders[order_status] = "delivered"
)
```

```dax
Average Review Score =
AVERAGE(reviews[review_score])
```

```dax
On-Time Orders =
CALCULATE(
    DISTINCTCOUNT(orders[order_id]),
    orders[order_status] = "delivered",
    NOT ISBLANK(orders[order_delivered_customer_date]),
    NOT ISBLANK(orders[order_estimated_delivery_date]),
    orders[order_delivered_customer_date] <= orders[order_estimated_delivery_date]
)
```

```dax
On-Time Delivery % =
DIVIDE([On-Time Orders], [Total Orders], 0)
```

**Important:** Depending on the model, the `Total Orders` denominator may include delivered orders with missing delivery timestamps. For a strict on-time percentage, create a separate eligible-delivery denominator using the same nonblank date conditions.
