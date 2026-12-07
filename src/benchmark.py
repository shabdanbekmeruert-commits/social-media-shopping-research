
import json
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parent.parent

with open(ROOT / "configs/config.json", encoding="utf-8") as file:
    config = json.load(file)

df = pd.read_csv(
    ROOT / config["dataset"]["processed_file"]
)

# Research questions
def correlation(x, y):
    rho, p_value = spearmanr(df[x], df[y])

    return {
        "spearman_rho": float(rho),
        "p_value": float(p_value)
    }

# RQ1
rq1 = correlation(
    "advertising_perception",
    "advertising_engagement"
)

# RQ2
rq2 = correlation(
    "advertising_exposure",
    "purchase_intention"
)

# RQ3
rq3 = correlation(
    "perceived_credibility",
    "purchase_decision"
)

# Logistic Regression
X = sm.add_constant(df["perceived_credibility"])
y = df["purchase_decision"]

model = sm.Logit(y, X).fit(disp=False)

predictions = model.predict(X)

# Baseline model
baseline_probability = y.mean()

baseline_predictions = np.full(
    len(y), baseline_probability
)

# Log Loss
def log_loss(actual, predicted):
    predicted = np.clip(predicted, 1e-15, 1 - 1e-15)

    return float(
        -np.mean(
            actual * np.log(predicted)
            + (1 - actual) * np.log(1 - predicted)
        )
    )

baseline_loss = log_loss(y, baseline_predictions)
model_loss = log_loss(y, predictions)

# Bonferroni correction
alpha = config["benchmark"]["significance_level"]
adjusted_alpha = alpha / 3

for result in [rq1, rq2, rq3]:
    result["significant"] = (
        result["p_value"] < alpha
    )

    result["bonferroni_significant"] = (
        result["p_value"] < adjusted_alpha
    )

# Data quality
raw = pd.read_csv(
    ROOT / config["dataset"]["input_file"]
)

# Final results
results = {
    "project": config["project_name"],
    "sample_type": config["dataset"]["sample_type"],
    "total_responses": len(raw),
    "valid_responses": len(df),

    "primary_metric": {
        "RQ2": rq2
    },

    "secondary_metrics": {
        "RQ1": rq1,
        "RQ3": rq3,

        "logistic_regression": {
            "intercept": float(model.params["const"]),
            "coefficient": float(
                model.params["perceived_credibility"]
            ),
            "p_value": float(
                model.pvalues["perceived_credibility"]
            ),
            "baseline_log_loss": baseline_loss,
            "model_log_loss": model_loss,
            "evaluation": "in-sample"
        },

        "purchase_decision_rate": float(y.mean())
    },

    "guardrail_metrics": {
        "missing_value_rate": float(
            raw.isnull().sum().sum() / raw.size
        ),
        "duplicate_responses": int(
            raw.duplicated().sum()
        ),
        "valid_response_rate": len(df) / len(raw)
    },

    "baseline_correlation": 0.0,
    "significance_level": alpha,
    "bonferroni_threshold": adjusted_alpha
}

# Save results
output = ROOT / config["dataset"]["output_file"]
output.parent.mkdir(parents=True, exist_ok=True)

with open(output, "w", encoding="utf-8") as file:
    json.dump(results, file, indent=4)

print(json.dumps(results, indent=4))
print("Benchmark completed successfully!")
