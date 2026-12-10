import json
from pathlib import Path

import pandas as pd
import matplotlib

matplotlib.use("Agg")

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
    fig.savefig(output / f"{name}.pdf", bbox_inches="tight")
    fig.savefig(output / f"{name}.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


rq1 = results["secondary_metrics"]["RQ1"]
rq2 = results["primary_metric"]["RQ2"]
rq3 = results["secondary_metrics"]["RQ3"]


# 1. RQ1: Advertising Perception and Engagement

fig, ax = plt.subplots(figsize=(8, 5))

sns.scatterplot(
    data=df,
    x="advertising_perception",
    y="advertising_engagement",
    s=80,
    alpha=0.7,
    ax=ax
)

ax.set_xlabel("Advertising Perception")
ax.set_ylabel("Advertising Engagement")
ax.set_title("Advertising Perception vs Engagement")

ax.text(
    0.03, 0.95,
    f"Spearman rho = {rq1['spearman_rho']:.3f}\n"
    f"p = {rq1['p_value']:.2e}\n"
    f"N = {len(df)}",
    transform=ax.transAxes,
    verticalalignment="top"
)

save_figure(fig, "perception_vs_engagement")


# 2. RQ2: Advertising Exposure and Purchase Intention

fig, ax = plt.subplots(figsize=(8, 5))

counts = (
    df.groupby(
        ["advertising_exposure", "purchase_intention"]
    )
    .size()
    .reset_index(name="count")
)

sns.scatterplot(
    data=counts,
    x="advertising_exposure",
    y="purchase_intention",
    size="count",
    sizes=(60, 350),
    alpha=0.7,
    ax=ax
)

ax.set_xlabel("Advertising Exposure")
ax.set_ylabel("Purchase Intention")
ax.set_title("Advertising Exposure vs Purchase Intention")

ax.set_xticks([1, 2, 3, 4, 5])
ax.set_yticks([1, 2, 3, 4, 5])

ax.text(
    0.03, 0.95,
    f"Spearman rho = {rq2['spearman_rho']:.3f}\n"
    f"p = {rq2['p_value']:.4f}\n"
    f"N = {len(df)}",
    transform=ax.transAxes,
    verticalalignment="top"
)

save_figure(fig, "advertising_vs_intention")


# 3. RQ3: Credibility and Purchase Decision

fig, ax = plt.subplots(figsize=(8, 5))

sns.boxplot(
    data=df,
    x="purchase_decision",
    y="perceived_credibility",
    ax=ax
)

sns.stripplot(
    data=df,
    x="purchase_decision",
    y="perceived_credibility",
    jitter=False,
    alpha=0.5,
    color="black",
    ax=ax
)

ax.set_xticks([0, 1])
ax.set_xticklabels(["No", "Yes"])
ax.set_xlabel("Purchase Decision")
ax.set_ylabel("Perceived Credibility")
ax.set_title("Credibility and Purchase Decision")

ax.text(
    0.03, 0.95,
    f"Spearman rho = {rq3['spearman_rho']:.3f}\n"
    f"p = {rq3['p_value']:.4f}",
    transform=ax.transAxes,
    verticalalignment="top"
)

save_figure(fig, "credibility_vs_purchase")


# 4. Distribution of Research Variables

fig, ax = plt.subplots(figsize=(10, 6))

variables = df[
    [
        "advertising_perception",
        "advertising_engagement",
        "advertising_exposure",
        "purchase_intention",
        "perceived_credibility"
    ]
].copy()

variables.columns = [
    "Perception",
    "Engagement",
    "Exposure",
    "Intention",
    "Credibility"
]

sns.boxplot(data=variables, ax=ax)

ax.set_ylabel("Score (1-5)")
ax.set_title("Distribution of Research Variables")

save_figure(fig, "distribution")


# 5. Logistic Regression vs Baseline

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


# 6. Spearman Correlations with 95% Confidence Intervals

research_results = [rq1, rq2, rq3]

labels = ["RQ1", "RQ2", "RQ3"]

rho = [
    item["spearman_rho"]
    for item in research_results
]

lower = [
    item["bootstrap_ci_95"]["lower"]
    for item in research_results
]

upper = [
    item["bootstrap_ci_95"]["upper"]
    for item in research_results
]

fig, ax = plt.subplots(figsize=(8, 5))

ax.errorbar(
    rho,
    labels,
    xerr=[
        [r - l for r, l in zip(rho, lower)],
        [u - r for r, u in zip(rho, upper)]
    ],
    fmt="o",
    capsize=6,
    markersize=8
)

ax.axvline(0, color="gray", linestyle="--")

ax.set_xlim(-1, 1)
ax.set_xlabel("Spearman Correlation")
ax.set_title("Spearman Correlations with 95% Bootstrap CIs")

ax.invert_yaxis()

save_figure(fig, "correlation_confidence_intervals")


# 7. Reliability Analysis: Cronbach's Alpha

raw = pd.read_csv(
    ROOT / config["dataset"]["input_file"]
)

raw.columns = [f"Q{i}" for i in range(1, 18)]

for col in ["Q7", "Q8"]:
    raw[col] = pd.to_numeric(
        raw[col].str.extract(r"(\d+)")[0]
    )


def cronbach_alpha(items):
    items = items.astype(float)
    k = items.shape[1]

    item_variance = items.var(ddof=1).sum()
    total_variance = items.sum(axis=1).var(ddof=1)

    return (
        k / (k - 1)
        * (1 - item_variance / total_variance)
    )


reliability = {
    "Perception": cronbach_alpha(
        raw[["Q4", "Q5", "Q6"]]
    ),
    "Engagement": cronbach_alpha(
        raw[["Q7", "Q8"]]
    ),
    "Credibility": cronbach_alpha(
        raw[["Q12", "Q13"]]
    )
}

fig, ax = plt.subplots(figsize=(8, 5))

bars = ax.bar(
    list(reliability.keys()),
    list(reliability.values())
)

ax.bar_label(bars, fmt="%.3f", padding=3)

ax.axhline(
    0.70,
    color="gray",
    linestyle="--",
    label="Reference threshold (0.70)"
)

ax.set_ylim(0, 1)
ax.set_ylabel("Cronbach's Alpha")
ax.set_title("Internal Consistency of Research Scales")
ax.legend()

save_figure(fig, "reliability_analysis")


# 8. Purchase Decision Distribution

counts = (
    df["purchase_decision"]
    .value_counts()
    .reindex([1, 0], fill_value=0)
)

fig, ax = plt.subplots(figsize=(7, 5))

bars = ax.bar(
    ["Yes", "No"],
    counts.values
)

labels = [
    f"{count} ({count / len(df) * 100:.1f}%)"
    for count in counts.values
]

ax.bar_label(bars, labels=labels, padding=4)

ax.set_ylabel("Number of Students")
ax.set_title("Purchase Decision After Social Media Advertising")
ax.set_ylim(0, len(df))

save_figure(fig, "purchase_decision_distribution")


print("All 8 visualizations completed successfully!")
