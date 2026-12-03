# my-data-analysis

This workspace contains the headerless `data.csv` breast-cell measurements and
reproducible Python charts.

## Streamlit app

`app.py` provides an interactive introduction to the data. Viewers can choose
any numeric measurement, a summary statistic, and a diagnosis group; the
selection updates both charts and the summary numbers. An optional checkbox
reveals a summary-statistics table for the selected measurement, with an
overall row and diagnosis-specific rows.
Beginner-friendly definitions, a variable-specific explanation with observed
range and distribution shape, and plain-English interpretations below each
displayed chart are included. It uses an elegant teal-and-coral palette with
a warm neutral background.
Optional plots include a box plot, selectable scatter plot, correlation
heatmap, PCA view of k-means groups, and a logistic-regression ROC curve.

Install the app dependencies and launch it from the workspace root:

```bash
python3 -m pip install -r requirements.txt
streamlit run app.py
```

## Files

- `app.py`: interactive dataset explorer.
- `.streamlit/config.toml`: Streamlit theme colors and typography.
- `requirements.txt`: dependencies for the Streamlit app.
- `scripts/data_profile.py`: profiles row and column counts and column ranges.
- `scripts/summary_statistics.py`: calculates count, mean, median, standard
  deviation, and quartiles for every numeric column.
- `scripts/pearson_correlations.py`: calculates pairwise Pearson correlations
  for the 30 numeric measurement columns.
- `scripts/group_difference_test.py`: compares mean radius across diagnosis
  groups, using Welch's t-test for two groups or one-way ANOVA for more.
- `scripts/logistic_diagnosis_model.py`: fits a scaled logistic regression
  model and evaluates diagnosis predictions on a held-out test split.
- `scripts/kmeans_clustering.py`: standardizes measurement columns, selects
  a cluster count by silhouette score, and summarizes the resulting groups.
- `method_assumptions_and_checks.md`: assumptions, possible violations, and
  practical validation checks for the analyses.
- `scripts/create_charts.py`: creates the radius histogram, diagnosis count,
  radius comparison, and mean measurement correlation charts.
- `summary_statistics.md`: readable summary-statistics table and explanations.
- `summary_statistics.csv`: machine-readable summary-statistics table.
- `strongest_pearson_correlations.md`: ranked strongest measurement
  correlations and an explanation of correlation versus causation.
- `pearson_correlations.csv`: full ranking of all 435 measurement pairs.
- `group_difference_test.md`: group comparison result and p-value explanation.
- `group_difference_test.csv`: machine-readable group comparison result.
- `logistic_diagnosis_evaluation.md`: explanation of the diagnosis model and
  held-out test results.
- `logistic_diagnosis_evaluation.csv`: machine-readable classification metrics.
- `kmeans_clustering_report.md`: chosen cluster count and plain-English group
  descriptions.
- `kmeans_cluster_assignments.csv`: cluster assignment for each sample.
- `kmeans_silhouette_scores.csv`: silhouette score for each tested cluster count.
- `diagnosis_counts.png`: diagnosis count bar chart.
- `radius_by_diagnosis_fixed.png`: radius box plot by diagnosis.
- `radius_mean_histogram.png`: radius mean histogram.
- `mean_measurement_correlations.png`: mean measurement correlation heatmap.

Run from the workspace root:

```bash
python3 scripts/data_profile.py
python3 scripts/summary_statistics.py
python3 scripts/pearson_correlations.py
python3 scripts/group_difference_test.py
python3 scripts/logistic_diagnosis_model.py
python3 scripts/kmeans_clustering.py
python3 scripts/create_charts.py
```
