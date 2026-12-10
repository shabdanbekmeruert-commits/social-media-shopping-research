# The Impact of Social Media Advertising on University Students’ Online Shopping Behavior

## Authors

- Shabdanbek Meruyert
- Mukhantaikyzy Madina

Narxoz University, 2026

## Overview

This research investigates the relationship between social media advertising and university students' online shopping behavior. The study focuses on advertising perception, engagement, exposure, perceived credibility, purchase intention, and purchase decisions.

The final analysis is based on real survey responses collected from 30 university students through Google Forms.

## Research Questions

1. How do university students perceive and interact with social media advertising when shopping online?
2. How is exposure to social media advertising related to online purchase intentions?
3. How is perceived advertising credibility related to online purchase decisions?

## Research Methodology

The study uses a quantitative, cross-sectional research design.

- Data collection: Google Forms survey
- Sample size: 30 university students
- Survey questions: 17
- Measurement scale: 5-point Likert scale
- Purchase decision: binary variable (0 = No, 1 = Yes)
- Sampling method: convenience sampling
- Significance level: 0.05

The statistical analysis includes:

- Descriptive statistics and 95% Wilson confidence interval for the purchase proportion
- Spearman rank correlation with individual 95% bootstrap confidence intervals
- Cronbach’s alpha and inter-item correlations for two-item measures
- Exploratory unadjusted logistic regression with odds ratios and confidence intervals
- Baseline comparison using Log Loss
- Bonferroni correction as a sensitivity analysis
- Data quality assessment
- Data visualization

The eight synthetic responses used during the initial pipeline development are excluded from the final research analysis.

## Dataset

The real survey dataset is stored in:

`data/raw/survey_responses.csv`

The processed dataset is stored in:

`data/processed/survey_cleaned.csv`

### Data Quality

| Indicator | Result |
|---|---:|
| Total responses | 30 |
| Missing values | 0 |
| Duplicate responses | 0 |
| Valid response rate | 100% |
| Students reporting purchases after advertising | 23/30 (76.7%) |
| 95% Wilson confidence interval | 59.1–88.2% |

Survey timestamps were removed from the shared dataset to reduce privacy risks.

## Research Results

### Spearman Correlation

| Research Question | Spearman rho | p-value | Bonferroni-adjusted p | 95% bootstrap CI | Significant after correction |
|---|---:|---:|---:|---|---|
| RQ1: Perception and Engagement | 0.7227 | 0.00000648 | 0.00001944 | [0.442, 0.903] | Yes |
| RQ2: Exposure and Purchase Intention | 0.4160 | 0.0222 | 0.0666 | [0.055, 0.720] | No |
| RQ3: Credibility and Purchase Decision | 0.0235 | 0.9018 | 1.0000 | [-0.329, 0.353] | No |

RQ1 shows a strong positive association. RQ2 shows a moderate positive association that is significant only before correction. RQ3 does not provide sufficient statistical evidence of an association.

Three exploratory two-sided correlation tests were conducted at alpha = 0.05. Bonferroni correction was applied as a sensitivity analysis (adjusted threshold: 0.0167). The individual bootstrap confidence intervals use 1000 resamples and seed 2026 and are not adjusted for multiple comparisons.

### Reliability Analysis

| Construct | Items | Cronbach’s alpha | Inter-item correlation |
|---|---:|---:|---:|
| Advertising perception | 3 | 0.778 | — |
| Advertising engagement | 2 | 0.701 | 0.542 |
| Perceived credibility | 2 | 0.404 | 0.254 |

Perception and engagement meet the conventional 0.70 threshold. Credibility has low internal consistency, which may have attenuated the observed RQ3 association. These estimates should be interpreted cautiously given the small sample and limited number of items.

### Logistic Regression and Baseline Comparison

| Metric | Result |
|---|---:|
| Credibility coefficient | 0.3850 |
| Coefficient standard error | 0.6123 |
| Coefficient p-value | 0.5296 |
| Coefficient 95% CI | [-0.815, 1.585] |
| Odds ratio | 1.470 |
| Odds ratio 95% CI | [0.443, 4.880] |
| Baseline Log Loss | 0.5433 |
| Logistic Regression Log Loss | 0.5366 |

The baseline is an intercept-only model.

The logistic regression model produces a slightly lower in-sample Log Loss than the baseline. However, the credibility coefficient is not statistically significant.

These results do not establish out-of-sample predictive performance.

## Visualizations

The pipeline generates eight visualizations:

1. Advertising Perception vs Engagement
2. Advertising Exposure vs Purchase Intention
3. Credibility vs Purchase Decision
4. Distribution of Research Variables
5. Logistic Regression vs Baseline
6. Correlation Confidence Intervals
7. Purchase Decision Distribution
8. Reliability Analysis

The pipeline writes visualizations in PNG and PDF formats to:

`reports/figures/`

## Project Structure

```text
social-media-shopping-research/
├── .github/
│   └── workflows/
├── configs/
│   └── config.json
├── data/
│   ├── raw/
│   │   └── survey_responses.csv
│   ├── processed/
│   │   ├── survey_cleaned.csv
│   │   └── metrics_summary.csv
│   └── sample/
├── docs/
├── reports/
│   └── figures/
├── results/
│   ├── benchmark_results.json
│   ├── reliability_results.json
│   └── survey_response_statistics.csv
├── src/
│   ├── process_data.py
│   ├── benchmark.py
│   └── visualize.py
├── Data_Cleaning_RESEARCH_METHODS.ipynb
├── Dockerfile
├── requirements.txt
├── README.md
├── .gitignore
└── LICENSE
```

## System Requirements

- Python 3.12
- Git
- Docker (optional)

Required Python libraries:

- pandas
- numpy
- scipy
- statsmodels
- matplotlib
- seaborn

## Quickstart Guide

### Clone the Repository

```bash
git clone https://github.com/shabdanbekmeruert-commits/social-media-shopping-research.git

cd social-media-shopping-research
```

### Option 1: Run with Python

Install the required dependencies:

```bash
python -m pip install -r requirements.txt
```

Run the complete research pipeline:

```bash
python src/process_data.py && python src/benchmark.py && python src/visualize.py
```

The pipeline automatically processes the survey data, calculates statistical results, and generates visualizations.

### Option 2: Run with Docker

Build the Docker image:

```bash
docker build -t social-media-study .
```

Run the complete pipeline and save the generated outputs locally:

```bash
docker run --rm \
  -v "$PWD/results:/app/results" \
  -v "$PWD/data/processed:/app/data/processed" \
  -v "$PWD/reports/figures:/app/reports/figures" \
  social-media-study
```

### Option 3: Jupyter Notebook

Install Jupyter:

```bash
python -m pip install notebook
```

Open the notebook from the repository root:

```bash
jupyter notebook Data_Cleaning_RESEARCH_METHODS.ipynb
```

The notebook documents the exploratory analysis. Use the Python or Docker pipeline above as the authoritative route for reproducing the final results.

## Expected Outputs

The research pipeline generates:

- `data/processed/survey_cleaned.csv`
- `data/processed/metrics_summary.csv`
- `results/benchmark_results.json`
- `results/reliability_results.json`
- `results/survey_response_statistics.csv`
- Eight visualizations in PNG format
- Eight visualizations in PDF format

## Reproducibility

The experiment settings are stored in `configs/config.json`.

The configuration includes:

- Random seed: 2026
- Bootstrap iterations: 1000
- Significance level: 0.05
- Baseline correlation: 0
- Expected number of responses: 30

The Dockerfile specifies Python 3.12.7.

The complete analysis can be reproduced using the provided dataset, configuration, Python scripts, and dependency list.

### Automated Reproduction with GitHub Actions

The automated workflow builds the Docker image, runs the complete pipeline, and exports the generated results.

To access the outputs, open the repository’s Actions tab, select a successful research pipeline run, and download the `research-results` artifact.

The workflow generates the complete figure set even if only selected figures are committed to the repository.

## Limitations

- The sample size is limited to 30 university students.
- Convenience sampling limits the generalizability of the results.
- Survey responses are self-reported.
- The study does not control for all possible confounding variables.
- The cross-sectional research design cannot establish causality.
- Logistic regression performance is evaluated in-sample.
- Perceived credibility has low internal consistency (alpha = 0.404).
- Three exploratory correlation tests were conducted without a prespecified multiple testing correction; only RQ1 remains significant after Bonferroni correction.

## Conclusion

The findings suggest that positive perceptions of social media advertising are associated with higher student engagement.

Advertising exposure is positively associated with purchase intention at the unadjusted significance level, although this result does not remain significant after Bonferroni correction.

Perceived advertising credibility does not show a statistically significant relationship with purchase decisions.

Further research should use larger and more diverse samples, validated credibility items, longitudinal or experimental designs, and independent data for predictive validation.

The findings do not establish causal effects or population-level conclusions.

## Citation

Shabdanbek, M., & Mukhantaikyzy, M. (2026). The Impact of Social Media Advertising on University Students' Online Shopping Behavior. Narxoz University Research Project.

## License

MIT License.
