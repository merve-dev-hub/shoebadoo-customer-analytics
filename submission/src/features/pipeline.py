import pandas as pd
from pathlib import Path



#Load raw datasets

PROJECT_ROOT = Path(__file__).resolve().parents[3]

DATA_PATH = PROJECT_ROOT / "data"
OUTPUT_PATH = PROJECT_ROOT / "submission" / "outputs"


def load_data():

    customers = pd.read_csv(DATA_PATH / "customers.csv")
    orders = pd.read_csv(DATA_PATH / "orders.csv")
    returns = pd.read_csv(DATA_PATH / "returns.csv")

    return customers, orders, returns

#Raw data transformations

def transform_raw_data(customers, orders, returns):

    customers = customers.copy()
    orders = orders.copy()
    returns = returns.copy()

    # Convert date columns
    customers["signup_date"] = pd.to_datetime(
        customers["signup_date"]
    )

    orders["order_date"] = pd.to_datetime(
        orders["order_date"]
    )

    returns["return_date"] = pd.to_datetime(
        returns["return_date"]
    )

    # Remove identical duplicate records
    orders = orders.drop_duplicates()

    # Standardize channel values
    orders["channel"] = (
        orders["channel"]
        .str.lower()
        .str.strip()
    )

    return customers, orders, returns

#RFM Feature Engineering

def calculate_rfm(customers, orders, as_of_date):

    as_of_date = pd.Timestamp(as_of_date)

    # Define a rolling 12-month observation window
    window_start = (
        as_of_date - pd.DateOffset(months=12)
        + pd.Timedelta(days=1)
    )

    # Only customers registered on or before snapshot date
    eligible_customers = customers[
        customers["signup_date"] <= as_of_date
    ].copy()

    # Only orders within the observation window
    # and known at the snapshot date
    eligible_orders = orders[
        (orders["order_date"] >= window_start)
        & (orders["order_date"] <= as_of_date)
        & (orders["revenue"] > 0)
    ].copy()

    # Aggregate orders at customer level
    rfm = (
        eligible_orders
        .groupby("customer_id")
        .agg(
            frequency=("order_id", "nunique"),
            monetary=("revenue", "sum"),
            last_order_date=("order_date", "max")
        )
        .reset_index()
    )

    # Keep all eligible customers
    # Customers without orders receive zero frequency and monetary
    features = eligible_customers.merge(
        rfm,
        on="customer_id",
        how="left",
        validate="one_to_one"
    )

    # Customers without orders
    features["frequency"] = (
        features["frequency"]
        .fillna(0)
        .astype(int)
    )

    features["monetary"] = (
        features["monetary"]
        .fillna(0)
    )

    # Calculate recency in days
    features["recency"] = (
        as_of_date - features["last_order_date"]
    ).dt.days

    # Add snapshot information
    features["as_of_date"] = as_of_date

    features["observation_window_start"] = window_start

    return features

#Additional Customer Features

def calculate_additional_features(
    orders,
    returns,
    as_of_date,
    base_features
):

    as_of_date = pd.Timestamp(as_of_date)

    window_start = (
        as_of_date - pd.DateOffset(months=12)
        + pd.Timedelta(days=1)
    )

    # Only consider positive orders within the observation window
    eligible_orders = orders[
        (orders["order_date"] >= window_start)
        & (orders["order_date"] <= as_of_date)
        & (orders["revenue"] > 0)
    ].copy()

    #1. Online Share

    channel_features = (
        eligible_orders
        .groupby("customer_id")
        .agg(
            online_orders=(
                "channel",
                lambda x: (x == "online").sum()
            ),
            total_orders=("order_id", "nunique")
        )
        .reset_index()
    )

    channel_features["online_share"] = (
        channel_features["online_orders"]
        / channel_features["total_orders"]
    )

    #2. Purchase Interval CV

    def calculate_interval_cv(group):

        dates = (
            group["order_date"]
            .drop_duplicates()
            .sort_values()
        )

        # At least 3 different purchase dates required
        if len(dates) < 3:
            return float("nan")

        intervals = dates.diff().dropna().dt.days

        mean_interval = intervals.mean()

        if mean_interval == 0:
            return float("nan")

        return intervals.std(ddof=0) / mean_interval

    interval_features = (
        eligible_orders
        .groupby("customer_id")
        .apply(calculate_interval_cv)
        .rename("purchase_interval_cv")
        .reset_index()
    )

    # 3. Return Rate

    # Only consider returns known at the snapshot date
    eligible_returns = returns[
        returns["return_date"] <= as_of_date
    ].copy()

    # Match returns to eligible orders
    matched_returns = eligible_returns.merge(
        eligible_orders[
            ["order_id", "customer_id", "order_date"]
        ],
        on="order_id",
        how="inner",
        validate="many_to_one"
    )

    # Exclude returns dated before the original order
    matched_returns = matched_returns[
        matched_returns["return_date"]
        >= matched_returns["order_date"]
    ]

    returned_orders = (
        matched_returns
        .groupby("customer_id")["order_id"]
        .nunique()
        .rename("returned_orders")
        .reset_index()
    )

    return_features = base_features[
        ["customer_id", "frequency"]
    ].copy()

    return_features = return_features.merge(
        returned_orders,
        on="customer_id",
        how="left",
        validate="one_to_one"
    )

    return_features["returned_orders"] = (
        return_features["returned_orders"].fillna(0)
    )

    return_features["return_rate"] = (
        return_features["returned_orders"]
        / return_features["frequency"].replace(0, float("nan"))
    )

    # 4. Combine additional features

    additional_features = base_features[
        ["customer_id"]
    ].copy()

    additional_features = additional_features.merge(
        channel_features[
            ["customer_id", "online_share"]
        ],
        on="customer_id",
        how="left",
        validate="one_to_one"
    )

    additional_features = additional_features.merge(
        interval_features,
        on="customer_id",
        how="left",
        validate="one_to_one"
    )

    additional_features = additional_features.merge(
        return_features[
            ["customer_id", "return_rate"]
        ],
        on="customer_id",
        how="left",
        validate="one_to_one"
    )

    return additional_features


#Run feature pipeline

def run_pipeline(as_of_date):

    customers, orders, returns = load_data()

    customers, orders, returns = transform_raw_data(
        customers,
        orders,
        returns
    )

    # Calculate RFM features
    features = calculate_rfm(
        customers,
        orders,
        as_of_date
    )

    # Calculate three additional features
    additional_features = calculate_additional_features(
        orders,
        returns,
        as_of_date,
        features
    )

    features = features.merge(
        additional_features,
        on="customer_id",
        how="left",
        validate="one_to_one"
    )

    return features

#Execute both snapshots

if __name__ == "__main__":

    OUTPUT_PATH.mkdir(parents=True, exist_ok=True)

    snapshot_dates = [
        "2024-06-30",
        "2024-12-31"
    ]

    for snapshot in snapshot_dates:

        features = run_pipeline(snapshot)

        output_file = (
            OUTPUT_PATH
            / f"rfm_{snapshot}.csv"
        )

        features.to_csv(output_file, index=False)

        print("\n" + "=" * 50)
        print(f"RFM SNAPSHOT: {snapshot}")
        print("=" * 50)

        print("Number of customers:", len(features))

        print("\nRFM Statistics:")

        print(
            features[
                ["recency", "frequency", "monetary"]
            ].describe()
        )

        print("\nCustomers without purchases:")

        print(
            (features["frequency"] == 0).sum()
        )

        print("\nSaved:", output_file)

        print("\nAdditional Feature Statistics:")

        print(
            features[
                [
                    "return_rate",
                    "online_share",
                    "purchase_interval_cv"
                ]
            ].describe()
        )