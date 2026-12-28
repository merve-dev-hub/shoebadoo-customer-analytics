import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path


#Paths and settings

PROJECT_ROOT = Path(__file__).resolve().parents[3]

OUTPUT_PATH = PROJECT_ROOT / "submission" / "outputs"

sns.set_theme(style="whitegrid", palette="deep")

#Load analysis results

segments = pd.read_csv(
    OUTPUT_PATH / "customer_segments_2024-12-31.csv"
)

channels = pd.read_csv(
    OUTPUT_PATH / "purchase_channel_analysis.csv"
)

# Visualization 1: Revenue by customer segment

segment_revenue = (
    segments.groupby("segment")["monetary"]
    .sum()
    .sort_values(ascending=False)
)

plt.figure(figsize=(10, 6))

ax = sns.barplot(
    x=segment_revenue.values / 1_000_000,
    y=segment_revenue.index,
    color="#2878B5"
)

plt.title(
    "Umsatz nach Kundensegment",
    fontsize=16,
    fontweight="bold"
)

plt.xlabel("Umsatz in Millionen Euro")
plt.ylabel("Kundensegment")

for container in ax.containers:
    ax.bar_label(container, fmt="%.2f", padding=5)

plt.tight_layout()

plt.savefig(
    OUTPUT_PATH / "revenue_by_segment.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

#Visualization 2: Customer distribution by segment

segment_counts = (
    segments["segment"]
    .value_counts()
    .sort_values(ascending=False)
)

plt.figure(figsize=(9, 7))

plt.pie(
    segment_counts.values,
    labels=segment_counts.index,
    autopct="%1.1f%%",
    startangle=90,
    colors=sns.color_palette("Blues", len(segment_counts)),
    wedgeprops={"edgecolor": "white"}
)

plt.title(
    "Kundenverteilung nach Segment",
    fontsize=16,
    fontweight="bold"
)

plt.tight_layout()

plt.savefig(
    OUTPUT_PATH / "customer_distribution.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

#Visualization 3: Average order value by purchase channel

plt.figure(figsize=(8, 6))

ax = sns.barplot(
    data=channels,
    x="channel",
    y="avg_order_value",
    hue="channel",
    legend=False,
    palette=["#2878B5", "#F28E2B"]
)

plt.title(
    "Durchschnittlicher Bestellwert nach Kaufkanal",
    fontsize=15,
    fontweight="bold"
)

plt.xlabel("Kaufkanal")
plt.ylabel("Durchschnittlicher Bestellwert (€)")

for container in ax.containers:
    ax.bar_label(container, fmt="%.2f €", padding=5)

plt.tight_layout()

plt.savefig(
    OUTPUT_PATH / "average_order_value_by_channel.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("All visualizations successfully created!")

print("\nSaved files:")
print("- revenue_by_segment.png")
print("- customer_distribution.png")
print("- average_order_value_by_channel.png")
