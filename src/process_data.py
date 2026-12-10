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

# Preserve original survey responses
raw_responses = df.copy()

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
        df[col].astype(str).str.extract(r"(\d+)")[0]
    )

df["Q9"] = df["Q9"].str.strip().map(frequency)

# Convert Likert-scale items to numeric values
likert_items = [
    "Q4", "Q5", "Q6", "Q7", "Q8",
    "Q9", "Q11", "Q12", "Q13"
]

for col in likert_items:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Validate individual survey items
if df[likert_items].isnull().any().any():
    raise ValueError("Missing or invalid Likert-scale values.")

if not df[likert_items].isin(range(1, 6)).all().all():
    raise ValueError("Likert-scale values must be between 1 and 5.")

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

print("\nDescriptive Statistics:")
print(summary.round(4))

# ==========================================
# Reliability Analysis: Cronbach's Alpha
# ==========================================

def cronbach_alpha(items):
    k = items.shape[1]

    if k < 2:
        return None

    item_variances = items.var(axis=0, ddof=1)
    total_variance = items.sum(axis=1).var(ddof=1)

    if total_variance <= 0:
        return None

    alpha = (k / (k - 1)) * (
        1 - item_variances.sum() / total_variance
    )

    return float(alpha)


scales = {
    "advertising_perception": ["Q4", "Q5", "Q6"],
    "advertising_engagement": ["Q7", "Q8"],
    "perceived_credibility": ["Q12", "Q13"]
}

reliability_results = {}

for scale, questions in scales.items():

    alpha_value = cronbach_alpha(df[questions])

    reliability_results[scale] = {
        "items": questions,
        "number_of_items": len(questions),
        "sample_size": len(df),
        "cronbach_alpha": alpha_value
    }

    # Additional information for two-item scales
    if len(questions) == 2:
        item_correlation = df[questions[0]].corr(
            df[questions[1]]
        )

        reliability_results[scale][
            "inter_item_correlation"
        ] = (
            float(item_correlation)
            if pd.notna(item_correlation)
            else None
        )

results_dir = ROOT / "results"
results_dir.mkdir(parents=True, exist_ok=True)

with open(
    results_dir / "reliability_results.json",
    "w",
    encoding="utf-8"
) as file:
    json.dump(reliability_results, file, indent=4)

print("\nReliability Analysis:")
print(json.dumps(reliability_results, indent=4))

# ==========================================
# Survey Response Statistics
# ==========================================

response_statistics = []

for question in raw_responses.columns:

    counts = raw_responses[question].value_counts(
        dropna=False
    )

    for response, count in counts.items():

        response_statistics.append({
            "question": question,
            "response": str(response),
            "count": int(count),
            "percentage": round(
                count / len(raw_responses) * 100, 2
            )
        })

response_statistics = pd.DataFrame(
    response_statistics
)

response_statistics.to_csv(
    results_dir / "survey_response_statistics.csv",
    index=False
)

# Print response distributions for research items
print("\nSurvey Response Statistics:")

research_questions = [
    "Q4", "Q5", "Q6", "Q7", "Q8",
    "Q9", "Q11", "Q12", "Q13", "Q14"
]

print(
    response_statistics[
        response_statistics["question"].isin(
            research_questions
        )
    ].to_string(index=False)
)

print("\nReliability analysis completed successfully!")
print("Survey response statistics completed successfully!")
print("Processing completed successfully!")
