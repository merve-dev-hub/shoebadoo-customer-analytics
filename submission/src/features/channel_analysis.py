import pandas as pd
from pathlib import Path


#Load datasets

PROJECT_ROOT = Path(__file__).resolve().parents[3]

DATA_PATH = PROJECT_ROOT / "data"
OUTPUT_PATH = PROJECT_ROOT / "submission" / "outputs"

customers = pd.read_csv(
    DATA_PATH / "customers.csv"
)

orders = pd.read_csv(
    DATA_PATH / "orders.csv"
)

returns = pd.read_csv(
    DATA_PATH / "returns.csv"
)

customers["signup_date"] = pd.to_datetime(
    customers["signup_date"]
)

orders["order_date"] = pd.to_datetime(
    orders["order_date"]
)

returns["return_date"] = pd.to_datetime(
    returns["return_date"]
)

#Define observation period

as_of_date = pd.Timestamp("2024-12-31")

start_date = as_of_date - pd.DateOffset(months=12)

orders = orders[
    (orders["order_date"] >= start_date)
    & (orders["order_date"] <= as_of_date)
    & (orders["revenue"] > 0)
].copy()

orders = orders.drop_duplicates()

customers = customers[
    customers["signup_date"] <= as_of_date
].copy()

#Aggregate customer order behavior

customer_orders = (
    orders
    .groupby("customer_id")
    .agg(
        frequency=("order_id", "nunique"),
        revenue=("revenue", "sum"),
        online_orders=(
            "channel",
            lambda x: (x == "online").sum()
        ),
        store_orders=(
            "channel",
            lambda x: (x == "store").sum()
        )
    )
    .reset_index()
)

customer_orders["online_share"] = (
    customer_orders["online_orders"]
    / customer_orders["frequency"]
)

#Calculate return behavior

valid_returns = returns[
    (returns["return_date"] <= as_of_date)
].copy()

valid_returns = valid_returns.merge(
    orders[["order_id"]],
    on="order_id",
    how="inner"
)

returned_orders = (
    valid_returns[["order_id"]]
    .drop_duplicates()
    .assign(returned=1)
)

order_returns = orders.merge(
    returned_orders,
    on="order_id",
    how="left"
)

order_returns["returned"] = (
    order_returns["returned"].fillna(0)
)

customer_returns = (
    order_returns
    .groupby("customer_id")
    .agg(
        returned_orders=("returned", "sum"),
        total_orders=("order_id", "nunique")
    )
    .reset_index()
)

customer_returns["return_rate"] = (
    customer_returns["returned_orders"]
    / customer_returns["total_orders"]
)

#Combine customer information

customer_analysis = customers.merge(
    customer_orders,
    on="customer_id",
    how="left"
)

customer_analysis = customer_analysis.merge(
    customer_returns[
        ["customer_id", "return_rate"]
    ],
    on="customer_id",
    how="left"
)

customer_analysis["frequency"] = (
    customer_analysis["frequency"].fillna(0)
)

customer_analysis["revenue"] = (
    customer_analysis["revenue"].fillna(0)
)

#Acquisition channel analysis

acquisition_analysis = (
    customer_analysis
    .groupby("acquisition_channel")
    .agg(
        customers=("customer_id", "count"),
        avg_revenue=("revenue", "mean"),
        total_revenue=("revenue", "sum"),
        avg_frequency=("frequency", "mean"),
        avg_online_share=("online_share", "mean"),
        avg_return_rate=("return_rate", "mean")
    )
    .reset_index()
)

#Order channel analysis

order_channel_analysis = (
    customer_orders
    .groupby("customer_id")
    .agg(
        avg_revenue=("revenue", "mean")
    )
)

channel_summary = (
    orders
    .groupby("channel")
    .agg(
        orders=("order_id", "nunique"),
        total_revenue=("revenue", "sum"),
        avg_order_value=("revenue", "mean")
    )
    .reset_index()
)


#Display results

print("\n" + "=" * 60)
print("ACQUISITION CHANNEL ANALYSIS")
print("=" * 60)

print(
    acquisition_analysis.round(2).to_string(index=False)
)

print("\n" + "=" * 60)
print("PURCHASE CHANNEL ANALYSIS")
print("=" * 60)

print(
    channel_summary.round(2).to_string(index=False)
)

#Save results

acquisition_analysis.to_csv(
    OUTPUT_PATH / "acquisition_channel_analysis.csv",
    index=False
)

channel_summary.to_csv(
    OUTPUT_PATH / "purchase_channel_analysis.csv",
    index=False
)

print("\nAnalysis successfully saved.")
