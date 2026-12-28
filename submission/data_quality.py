import pandas as pd

customers = pd.read_csv("data/customers.csv")
orders = pd.read_csv("data/orders.csv")
returns = pd.read_csv("data/returns.csv")

datasets = {
    "customers": customers,
    "orders": orders,
    "returns": returns
}

for name, df in datasets.items():

    print("\n" + "=" * 50)
    print(f"DATASET: {name.upper()}")
    print("=" * 50)

    print(f"Number of rows: {df.shape[0]}")
    print(f"Number of columns: {df.shape[1]}")

    print("\nColumn names:")
    print(df.columns.tolist())

    print("\nData types:")
    print(df.dtypes)

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nDuplicate rows:")
    print(df.duplicated().sum())


print("\n" + "=" * 50)
print("DATA QUALITY DEEP DIVE")
print("=" * 50)


# Check customer IDs

print("\n--- Customer ID Check ---")

print("Total customer rows:", len(customers))
print("Unique customer IDs:", customers["customer_id"].nunique())


# Check duplicate order IDs

print("\n--- Order ID Check ---")

print("Total orders:", len(orders))
print("Unique order IDs:", orders["order_id"].nunique())

print(
    "Duplicate order IDs:",
    orders["order_id"].duplicated().sum()
)


# Missing values by sales channel

print("\n--- Missing Values by Channel ---")

print(
    orders.groupby("channel")
    [["store_id", "campaign_code"]]
    .apply(lambda x: x.isnull().mean().round(3))
)


# Check whether orders reference existing customers

print("\n--- Customer Relationship Check ---")

unknown_customers = orders[
    ~orders["customer_id"].isin(customers["customer_id"])
]

print("Orders without matching customer:", len(unknown_customers))


# Check whether returns reference existing orders

print("\n--- Returns Relationship Check ---")

unknown_orders = returns[
    ~returns["order_id"].isin(orders["order_id"])
]

print("Returns without matching order:", len(unknown_orders))


# Check date ranges

print("\n--- Date Range Check ---")

for column, df, name in [
    ("signup_date", customers, "Customers"),
    ("order_date", orders, "Orders"),
    ("return_date", returns, "Returns")
]:

    dates = pd.to_datetime(df[column], errors="coerce")

    print(f"\n{name}:")
    print("Earliest date:", dates.min())
    print("Latest date:", dates.max())
    print("Invalid dates:", dates.isna().sum())


print("\n" + "=" * 50)
print("FINAL DATA QUALITY CHECKS")
print("=" * 50)


# Investigate duplicate orders

print("\n--- Duplicate Orders ---")

duplicate_orders = orders[
    orders.duplicated(subset="order_id", keep=False)
]

print("Rows with duplicate order IDs:", len(duplicate_orders))
print("Affected order IDs:", duplicate_orders["order_id"].nunique())

# Check whether duplicate records are identical
print(
    "Identical duplicate rows:",
    duplicate_orders.duplicated().sum()
)


# Investigate unmatched returns

print("\n--- Unmatched Returns ---")

unmatched_returns = returns[
    ~returns["order_id"].isin(orders["order_id"])
]

print("Unmatched returns:", len(unmatched_returns))
print("Unique unmatched order IDs:",
      unmatched_returns["order_id"].nunique())

print("\nSample of unmatched returns:")
print(unmatched_returns.head(10))


# Customers registered after snapshot dates

print("\n--- Future Customer Registrations ---")

customers["signup_date"] = pd.to_datetime(customers["signup_date"])

snapshot_dates = [
    "2024-06-30",
    "2024-12-31"
]

for snapshot in snapshot_dates:

    snapshot = pd.Timestamp(snapshot)

    future_customers = (
        customers["signup_date"] > snapshot
    ).sum()

    print(
        f"Customers registered after {snapshot.date()}:",
        future_customers
    )


# Check invalid business values

print("\n--- Business Value Checks ---")

print("Revenue <= 0:", (orders["revenue"] <= 0).sum())
print("Items <= 0:", (orders["items"] <= 0).sum())
print("Refund amount < 0:", (returns["refund_amount"] < 0).sum())


# Check channel values

print("\n--- Channel Values ---")

print(orders["channel"].value_counts(dropna=False))


#Investigate negative values

print("\n--- Non-positive Revenue ---")

non_positive_revenue = orders[orders["revenue"] <= 0]

print("Number of records:", len(non_positive_revenue))

print("\nRevenue distribution:")
print(non_positive_revenue["revenue"].describe())

print("\nSample:")
print(
    non_positive_revenue[
        ["order_id", "channel", "revenue", "items"]
    ].head(10)
)


print("\n--- Negative Refund Amounts ---")

negative_refunds = returns[returns["refund_amount"] < 0]

print("Number of records:", len(negative_refunds))

print("\nSample:")
print(
    negative_refunds[
        ["return_id", "order_id", "refund_amount", "reason_code"]
    ].head(10)
)

