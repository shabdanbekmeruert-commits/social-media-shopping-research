
import json
from pathlib import Path

import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parent.parent

with open(ROOT / "configs/config.json", encoding="utf-8") as file:
    config = json.load(file)

df = pd.read_csv(ROOT / config["dataset"]["input_file"])

# Data quality checks
print("Total responses:", len(df))
print("Missing values:", df.isnull().sum().sum())
print("Duplicate responses:", df.duplicated().sum())

# Rename survey questions
df.columns = [f"Q{i}" for i in range(1, 18)]

# Convert frequency responses to numeric scores
frequency = {
    "Never": 1,
    "Rarely": 2,
    "Sometimes": 3,
    "Often": 4,
    "Always": 5
}

for col in ["Q7", "Q8"]:
    df[col] = pd.to_numeric(
        df[col].str.extract(r"(\d+)")[0]
    )

df["Q9"] = df["Q9"].str.strip().map(frequency)

# Create research variables
cleaned = pd.DataFrame()

cleaned["student_id"] = range(1, len(df) + 1)

cleaned["advertising_perception"] = (
    df[["Q4", "Q5", "Q6"]].mean(axis=1)
)

cleaned["advertising_engagement"] = (
    df[["Q7", "Q8"]].mean(axis=1)
)

cleaned["advertising_exposure"] = df["Q9"]

cleaned["purchase_intention"] = df["Q11"]

cleaned["perceived_credibility"] = (
    df[["Q12", "Q13"]].mean(axis=1)
)

cleaned["purchase_decision"] = (
    df["Q14"].str.strip().map({"Yes": 1, "No": 0})
)

# Validate processed data
if cleaned.isnull().any().any():
    raise ValueError("Missing or invalid research values.")

# Save cleaned dataset
output = ROOT / config["dataset"]["processed_file"]
output.parent.mkdir(parents=True, exist_ok=True)

cleaned.to_csv(output, index=False)

# Descriptive statistics
variables = cleaned.drop(columns="student_id")

summary = pd.DataFrame({
    "Mean": variables.mean(),
    "SD": variables.std(),
    "Median": variables.median(),
    "p95": variables.quantile(0.95),
    "p99": variables.quantile(0.99)
})

# Bootstrap confidence intervals
rng = np.random.default_rng(
    config["benchmark"]["random_seed"]
)

ci_lower = []
ci_upper = []

for col in variables.columns:
    values = variables[col].to_numpy()

    means = [
        rng.choice(
            values, size=len(values), replace=True
        ).mean()
        for _ in range(
            config["benchmark"]["bootstrap_iterations"]
        )
    ]

    ci_lower.append(np.percentile(means, 2.5))
    ci_upper.append(np.percentile(means, 97.5))

summary["CI Lower"] = ci_lower
summary["CI Upper"] = ci_upper

summary.to_csv(
    ROOT / "data/processed/metrics_summary.csv",
    index_label="metric"
)

print(summary.round(4))
print("Processing completed successfully!")
