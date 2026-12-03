# Assumptions and checks for the analyses

This checklist covers the analyses run on `data.csv`: descriptive summaries
and charts, Pearson correlations, Welch's two-sample t-test, logistic
regression, and k-means clustering. No linear regression or ANOVA was run.
The t-test was Welch's version, which does not assume equal group variances.

## Data-wide checks

- The file has 569 rows and 32 fields per row; the diagnosis labels are `B`
  and `M`, and no blank cells or duplicate IDs were found.
- These checks do not establish that the measurements are accurate, that the
  samples are representative, or that each row is an independent patient.
- Confirm how samples were selected and measured, what an observation
  represents, and whether any patient contributed multiple rows. Repeated or
  related observations can invalidate ordinary independence assumptions and
  make uncertainty look smaller than it is.
- There are more benign than malignant samples (357 versus 212). This is not
  an extreme imbalance, but report class-specific performance rather than
  accuracy alone.
- The ID is an identifier, not a biological measurement; it was excluded from
  correlation, prediction, and clustering.

## Descriptive statistics and charts

Means, medians, quartiles, histograms, and box plots do not require normality
or a linear relationship. They do depend on correct, comparable measurements
and on the dataset being appropriate for the question. A histogram's visual
shape can change with bin width. In a box plot, points beyond the whiskers
(commonly 1.5 times the interquartile range) are flags for inspection, not
proof of bad data.

## Pearson correlation

- Pearson's `r` describes a **linear** relationship between two numeric
  columns. A curved relationship can be strong but have a modest Pearson
  correlation.
- Correlation is sensitive to influential outliers. The radius histogram
  showed a right tail, and the radius box plot flagged a few outlying values;
  inspect scatterplots and the points' provenance before relying on a
  correlation.
- Independence matters for formal p-values and confidence intervals. The
  reported analysis ranked correlations only; it did not test their
  statistical significance.
- Several measurements are closely related by construction or meaning
  (radius, perimeter, and area). Their high correlations are not independent
  pieces of evidence and do not imply cause and effect.

**Check:** plot the strongest and decision-relevant pairs as scatterplots,
look for curves and influential observations, and confirm the measurements
are comparable across samples.

## Welch's two-sample t-test

- The test compares group **means** and assumes observations are independent.
- For exact small-sample inference, values within each group should be
  approximately normal; with these group sizes (357 benign, 212 malignant),
  the mean comparison is generally more robust, but severe skew or influential
  outliers can still matter.
- Welch's test does **not** require equal variances. The observed group
  standard deviations differed (about 1.78 benign versus 3.20 malignant), so
  Welch's choice is appropriate.
- If this radius comparison was selected after trying many columns, the
  nominal p-value does not account for that search; multiple comparisons can
  increase the chance of a false-positive finding.

**Check:** verify patient-level independence and inspect group-specific
histograms or Q-Q plots. Do not remove flagged observations automatically;
check whether they are valid measurements. If conclusions are sensitive to
distribution shape or individual points, compare with a robust or
permutation-based analysis.

## Logistic regression for diagnosis

- The target must be categorical; here it was binary (`B` or `M`).
- Ordinary logistic regression assumes independent observations and a
  roughly **linear relationship between each numeric predictor and the
  log-odds** of the outcome (not a linear relationship between predictors
  and the category itself).
- Strongly correlated predictors can make individual model coefficients
  unstable and harder to interpret. Radius, perimeter, and area measurements
  are highly correlated in this dataset. Scaling was fit on the training data
  only, and the model uses regularization, but neither makes the predictors
  independent.
- The evaluation used one stratified 80/20 split (455 training, 114 test)
  with a fixed seed. This avoids evaluating on the training rows, but results
  may vary with another split. A single split does not establish performance
  on a different clinic or future population.

**Check:** use repeated stratified cross-validation for a more stable
estimate; inspect calibration and class-specific errors; check log-odds
linearity and whether performance changes materially when correlated
predictors are removed or grouped. For a real deployment, test on independent,
representative data collected in the intended setting.

## K-means clustering

- K-means needs numeric features and groups samples using Euclidean distance.
  Standardization was used because the columns have very different units and
  ranges.
- It works best when groups are reasonably compact and round-shaped, with
  similar spread. It can perform poorly for curved, overlapping, or
  differently sized/dense groups.
- Outliers can pull cluster centers. Strongly correlated or redundant columns
  can also give one underlying concept (such as cell size) extra influence
  because several related columns enter the distance calculation.
- The silhouette score selected 2 clusters as best among the tested choices
  from 2 through 8 (score 0.345). This is a heuristic and indicates
  imperfect separation; it does not prove that exactly two natural groups
  exist. K-means assigns every row to some cluster, including borderline
  samples.
- Diagnosis was not used to fit clusters; its distribution was inspected
  afterward. The overlap in diagnoses means cluster membership is not
  equivalent to diagnosis.

**Check:** inspect silhouette plots and cluster stability across random seeds
and resampled data; compare alternative feature sets or reduce redundant
features; review borderline samples and outliers. Treat clusters as a
description of this dataset, not as diagnoses or established biological
subtypes.

## Before trusting a result

1. Confirm the sampling process, measurement definitions, and independence of
   rows with the data owner.
2. Inspect distributions and relevant scatterplots, especially for outliers,
   non-linearity, and the strongest correlations.
3. Recheck key conclusions using robust methods or repeated resampling.
4. Validate predictive performance on new, representative data; do not treat
   a good score on one split as a guarantee.
5. Separate statistical evidence from practical or clinical importance and
   avoid interpreting association as causation.
