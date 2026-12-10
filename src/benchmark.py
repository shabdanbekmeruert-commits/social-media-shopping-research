import json
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

from scipy.stats import spearmanr
from statsmodels.stats.proportion import proportion_confint

ROOT = Path(__file__).resolve().parent.parent

with open(ROOT / "configs/config.json", encoding="utf-8") as file:
    config = json.load(file)

df = pd.read_csv(
    ROOT / config["dataset"]["processed_file"]
)

# Statistical settings
alpha = config["benchmark"]["significance_level"]
adjusted_alpha = alpha / 3

seed = config["benchmark"]["random_seed"]
bootstrap_iterations = config["benchmark"]["bootstrap_iterations"]

rng = np.random.default_rng(seed)


# Bootstrap confidence interval for Spearman correlation
def bootstrap_ci(x, y):
    x = np.asarray(x)
    y = np.asarray(y)

    n = len(x)
    correlations = []

    for _ in range(bootstrap_iterations):
        indices = rng.integers(0, n, size=n)

        x_sample = x[indices]
        y_sample = y[indices]

        if np.unique(x_sample).size < 2:
            continue

        if np.unique(y_sample).size < 2:
            continue

        rho, _ = spearmanr(x_sample, y_sample)

        if np.isfinite(rho):
            correlations.append(rho)

    if not correlations:
        raise ValueError("No valid bootstrap correlations")

    lower, upper = np.percentile(
        correlations, [2.5, 97.5]
    )

    return {
        "lower": float(lower),
        "upper": float(upper),
        "confidence_level": 0.95,
        "valid_iterations": len(correlations)
    }


# Research questions
def correlation(x, y):
    rho, p_value = spearmanr(df[x], df[y])

    adjusted_p = min(float(p_value) * 3, 1.0)

    return {
        "spearman_rho": float(rho),
        "p_value": float(p_value),
        "bonferroni_adjusted_p_value": adjusted_p,
        "significant": bool(p_value < alpha),
        "bonferroni_significant": bool(
            adjusted_p < alpha
        ),
        "bootstrap_ci_95": bootstrap_ci(
            df[x], df[y]
        )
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


# Exploratory Logistic Regression
X = sm.add_constant(df["perceived_credibility"])
y = df["purchase_decision"]

model = sm.Logit(y, X).fit(disp=False)

predictions = model.predict(X)

coefficient = float(
    model.params["perceived_credibility"]
)

standard_error = float(
    model.bse["perceived_credibility"]
)

p_value_logistic = float(
    model.pvalues["perceived_credibility"]
)

coefficient_ci = model.conf_int(alpha=0.05).loc[
    "perceived_credibility"
]

ci_lower = float(coefficient_ci.iloc[0])
ci_upper = float(coefficient_ci.iloc[1])

odds_ratio = float(np.exp(coefficient))

odds_ratio_ci_lower = float(np.exp(ci_lower))
odds_ratio_ci_upper = float(np.exp(ci_upper))


# Intercept-only baseline model
baseline_probability = y.mean()

baseline_predictions = np.full(
    len(y), baseline_probability
)


# Log Loss
def log_loss(actual, predicted):
    predicted = np.clip(
        predicted, 1e-15, 1 - 1e-15
    )

    return float(
        -np.mean(
            actual * np.log(predicted)
            + (1 - actual) * np.log(1 - predicted)
        )
    )


baseline_loss = log_loss(y, baseline_predictions)
model_loss = log_loss(y, predictions)


# Purchase decision rate and Wilson confidence interval
purchase_count = int(y.sum())
total_count = len(y)

purchase_rate = float(y.mean())

wilson_lower, wilson_upper = proportion_confint(
    count=purchase_count,
    nobs=total_count,
    alpha=0.05,
    method="wilson"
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
            "coefficient": coefficient,
            "standard_error": standard_error,
            "p_value": p_value_logistic,

            "coefficient_ci_95": {
                "lower": ci_lower,
                "upper": ci_upper
            },

            "odds_ratio": odds_ratio,

            "odds_ratio_ci_95": {
                "lower": odds_ratio_ci_lower,
                "upper": odds_ratio_ci_upper
            },

            "baseline_log_loss": baseline_loss,
            "model_log_loss": model_loss,
            "evaluation": "in-sample",
            "analysis_type": "exploratory"
        },

        "purchase_decision_rate": purchase_rate,

        "purchase_decision_count": purchase_count,

        "purchase_rate_wilson_ci_95": {
            "lower": float(wilson_lower),
            "upper": float(wilson_upper)
        }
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
    "bonferroni_threshold": adjusted_alpha,
    "multiple_testing_method": "Bonferroni",
    "number_of_correlation_tests": 3,
    "bootstrap_iterations": bootstrap_iterations,
    "random_seed": seed
}


# Save results
output = ROOT / config["dataset"]["output_file"]

output.parent.mkdir(
    parents=True, exist_ok=True
)

with open(output, "w", encoding="utf-8") as file:
    json.dump(results, file, indent=4, allow_nan=False)

print(json.dumps(results, indent=4))
print("Benchmark completed successfully!")
