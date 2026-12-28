import pandas as pd
from pathlib import Path


#Load data

PROJECT_ROOT = Path(__file__).resolve().parents[3]

DATA_PATH = PROJECT_ROOT / "data"
OUTPUT_PATH = PROJECT_ROOT / "submission" / "outputs"


def load_data():

    features = pd.read_csv(
        OUTPUT_PATH / "rfm_2024-12-31.csv"
    )

    orders = pd.read_csv(
        DATA_PATH / "orders.csv"
    )

    orders["order_date"] = pd.to_datetime(
        orders["order_date"]
    )

    features["signup_date"] = pd.to_datetime(
        features["signup_date"]
    )

    return features, orders

#Customer Segmentation

def assign_segments(features, orders, as_of_date):

    as_of_date = pd.Timestamp(as_of_date)

    features = features.copy()
    orders = orders.copy()

    # Remove identical duplicate orders
    orders = orders.drop_duplicates()

    # Only use positive orders known at snapshot date
    historical_orders = orders[
        (orders["order_date"] <= as_of_date)
        & (orders["revenue"] > 0)
    ].copy()

    # Determine the last purchase date per customer
    last_purchase = (
        historical_orders
        .groupby("customer_id")["order_date"]
        .max()
        .reset_index()
        .rename(columns={
            "order_date": "last_purchase_date"
        })
    )

    features = features.merge(
        last_purchase,
        on="customer_id",
        how="left",
        validate="one_to_one"
    )

    # Calculate days since last purchase
    features["historical_recency"] = (
        as_of_date - features["last_purchase_date"]
    ).dt.days

    # Assign segments

    conditions = [
        features["last_purchase_date"].isna(),

        features["historical_recency"] > 180,

        features["historical_recency"].between(
            91, 180
        ),

        (
            (features["historical_recency"] <= 60)
            & (features["frequency"] >= 5)
        ),

        (
            (features["historical_recency"] <= 90)
            & (features["frequency"] >= 2)
        )
    ]

    segments = [
        "New / No Purchase",
        "Lost",
        "At Risk",
        "Champions",
        "Loyal"
    ]

    features["segment"] = "New / Occasional"

    features["segment"] = pd.Series(
        pd.NA,
        index=features.index,
        dtype="object"
    )

    for condition, segment in zip(conditions, segments):

        features.loc[
            condition & features["segment"].isna(),
            "segment"
        ] = segment

    features["segment"] = (
        features["segment"]
        .fillna("New / Occasional")
    )

    return features

#Segment Analysis

def analyze_segments(features):

    segment_analysis = (
        features
        .groupby("segment")
        .agg(
            customers=("customer_id", "count"),
            total_revenue=("monetary", "sum"),
            avg_revenue=("monetary", "mean"),
            avg_return_rate=("return_rate", "mean"),
            avg_frequency=("frequency", "mean")
        )
        .reset_index()
    )

    segment_analysis["customer_share"] = (
        segment_analysis["customers"]
        / segment_analysis["customers"].sum()
        * 100
    )

    return segment_analysis

#Execute segmentation

if __name__ == "__main__":

    features, orders = load_data()

    features = assign_segments(
        features,
        orders,
        "2024-12-31"
    )

    results = analyze_segments(features)

    # Save customer-level segments
    features.to_csv(
        OUTPUT_PATH / "customer_segments_2024-12-31.csv",
        index=False
    )

    # Save segment-level analysis
    results.to_csv(
        OUTPUT_PATH / "segment_analysis_2024-12-31.csv",
        index=False
    )

    print("\n" + "=" * 50)
    print("CUSTOMER SEGMENTATION: 2024-12-31")
    print("=" * 50)

    print("\nNumber of customers per segment:")

    print(
        features["segment"].value_counts()
    )

    print("\nSegment Analysis:")

    print(
        results.round(2).to_string(index=False)
    )