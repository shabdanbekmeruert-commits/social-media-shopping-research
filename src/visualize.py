
import json
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

ROOT = Path(__file__).resolve().parent.parent

with open(ROOT / "configs/config.json", encoding="utf-8") as file:
    config = json.load(file)

df = pd.read_csv(
    ROOT / config["dataset"]["processed_file"]
)

with open(ROOT / config["dataset"]["output_file"], encoding="utf-8") as file:
    results = json.load(file)

output = ROOT / "reports/figures"
output.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid", palette="colorblind")


def save_figure(fig, name):
    fig.tight_layout()
    fig.savefig(output / f"{name}.pdf")
    fig.savefig(output / f"{name}.png", dpi=300)
    plt.close(fig)


# RQ1: Advertising Perception and Engagement

fig, ax = plt.subplots(figsize=(8, 5))

sns.scatterplot(
    data=df,
    x="advertising_perception",
    y="advertising_engagement",
    size=None,
    s=80,
    alpha=0.7,
    ax=ax
)

ax.set_xlabel("Advertising Perception")
ax.set_ylabel("Advertising Engagement")
ax.set_title("Advertising Perception vs Engagement")

save_figure(fig, "perception_vs_engagement")


# RQ2: Advertising Exposure and Purchase Intention

fig, ax = plt.subplots(figsize=(8, 5))

sns.regplot(
    data=df,
    x="advertising_exposure",
    y="purchase_intention",
    ci=None,
    scatter_kws={"s": 70, "alpha": 0.7},
    ax=ax
)

ax.set_xlabel("Advertising Exposure")
ax.set_ylabel("Purchase Intention")
ax.set_title("Advertising Exposure vs Purchase Intention")

ax.set_xticks([1, 2, 3, 4, 5])
ax.set_yticks([1, 2, 3, 4, 5])

save_figure(fig, "advertising_vs_intention")


# RQ3: Credibility and Purchase Decision

fig, ax = plt.subplots(figsize=(8, 5))

sns.boxplot(
    data=df,
    x="purchase_decision",
    y="perceived_credibility",
    ax=ax
)

ax.set_xticks([0, 1])
ax.set_xticklabels(["No", "Yes"])
ax.set_xlabel("Purchase Decision")
ax.set_ylabel("Perceived Credibility")
ax.set_title("Credibility and Purchase Decision")

save_figure(fig, "credibility_vs_purchase")


# Distribution of Research Variables

fig, ax = plt.subplots(figsize=(10, 6))

variables = df[
    [
        "advertising_perception",
        "advertising_engagement",
        "advertising_exposure",
        "purchase_intention",
        "perceived_credibility"
    ]
]

sns.boxplot(data=variables, ax=ax)

ax.set_ylabel("Score (1-5)")
ax.set_title("Distribution of Research Variables")

plt.xticks(rotation=25, ha="right")

save_figure(fig, "distribution")


# Logistic Regression vs Baseline

logistic = results["secondary_metrics"]["logistic_regression"]

labels = ["Baseline", "Logistic Regression"]

values = [
    logistic["baseline_log_loss"],
    logistic["model_log_loss"]
]

fig, ax = plt.subplots(figsize=(7, 5))

bars = ax.bar(labels, values)

ax.bar_label(bars, fmt="%.4f", padding=3)

ax.set_ylabel("Log Loss")
ax.set_title("In-Sample Model Comparison")
ax.set_ylim(0, max(values) * 1.15)

save_figure(fig, "model_comparison")

print("Visualization completed successfully!")
