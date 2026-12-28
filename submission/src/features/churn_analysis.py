import pandas as pd
from pathlib import Path


#Load customer features

PROJECT_ROOT = Path(__file__).resolve().parents[3]

OUTPUT_PATH = PROJECT_ROOT / "submission" / "outputs"

features = pd.read_csv(
    OUTPUT_PATH / "customer_segments_2024-12-31.csv"
)

#Compare features by segment

churn_analysis = (
    features
    .groupby("segment")
    .agg(
        customers=("customer_id", "count"),
        avg_recency=("historical_recency", "mean"),
        avg_frequency=("frequency", "mean"),
        avg_monetary=("monetary", "mean"),
        avg_return_rate=("return_rate", "mean"),
        avg_online_share=("online_share", "mean"),
        avg_purchase_interval_cv=("purchase_interval_cv", "mean")
    )
    .reset_index()
)


#Display results

print("\n" + "=" * 70)
print("CHURN SIGNAL ANALYSIS: 2024-12-31")
print("=" * 70)

print(
    churn_analysis.round(2).to_string(index=False)
)

#Save results

churn_analysis.to_csv(
    OUTPUT_PATH / "churn_signal_analysis.csv",
    index=False
)

print("\nSaved: churn_signal_analysis.csv")