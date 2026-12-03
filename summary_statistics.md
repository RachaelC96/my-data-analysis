# Summary statistics for numeric columns

Statistics are calculated across all 569 samples. Quartiles use linear interpolation; standard deviation is the sample standard deviation.

> `id` is included because it is stored as a number, but it is only a label for each sample. Its mean, spread, and quartiles do not describe a biological measurement.

| Numeric column | Count | Mean | Median | Standard deviation | Q1 (25%) | Q3 (75%) |
|---|---:|---:|---:|---:|---:|---:|
| id | 569 | 3.037e+07 | 9.06e+05 | 1.25e+08 | 8.692e+05 | 8.813e+06 |
| radius_mean | 569 | 14.13 | 13.37 | 3.524 | 11.7 | 15.78 |
| texture_mean | 569 | 19.29 | 18.84 | 4.301 | 16.17 | 21.8 |
| perimeter_mean | 569 | 91.97 | 86.24 | 24.3 | 75.17 | 104.1 |
| area_mean | 569 | 654.9 | 551.1 | 351.9 | 420.3 | 782.7 |
| smoothness_mean | 569 | 0.09636 | 0.09587 | 0.01406 | 0.08637 | 0.1053 |
| compactness_mean | 569 | 0.1043 | 0.09263 | 0.05281 | 0.06492 | 0.1304 |
| concavity_mean | 569 | 0.0888 | 0.06154 | 0.07972 | 0.02956 | 0.1307 |
| concave_points_mean | 569 | 0.04892 | 0.0335 | 0.0388 | 0.02031 | 0.074 |
| symmetry_mean | 569 | 0.1812 | 0.1792 | 0.02741 | 0.1619 | 0.1957 |
| fractal_dimension_mean | 569 | 0.0628 | 0.06154 | 0.00706 | 0.0577 | 0.06612 |
| radius_se | 569 | 0.4052 | 0.3242 | 0.2773 | 0.2324 | 0.4789 |
| texture_se | 569 | 1.217 | 1.108 | 0.5516 | 0.8339 | 1.474 |
| perimeter_se | 569 | 2.866 | 2.287 | 2.022 | 1.606 | 3.357 |
| area_se | 569 | 40.34 | 24.53 | 45.49 | 17.85 | 45.19 |
| smoothness_se | 569 | 0.007041 | 0.00638 | 0.003003 | 0.005169 | 0.008146 |
| compactness_se | 569 | 0.02548 | 0.02045 | 0.01791 | 0.01308 | 0.03245 |
| concavity_se | 569 | 0.03189 | 0.02589 | 0.03019 | 0.01509 | 0.04205 |
| concave_points_se | 569 | 0.0118 | 0.01093 | 0.00617 | 0.007638 | 0.01471 |
| symmetry_se | 569 | 0.02054 | 0.01873 | 0.008266 | 0.01516 | 0.02348 |
| fractal_dimension_se | 569 | 0.003795 | 0.003187 | 0.002646 | 0.002248 | 0.004558 |
| radius_worst | 569 | 16.27 | 14.97 | 4.833 | 13.01 | 18.79 |
| texture_worst | 569 | 25.68 | 25.41 | 6.146 | 21.08 | 29.72 |
| perimeter_worst | 569 | 107.3 | 97.66 | 33.6 | 84.11 | 125.4 |
| area_worst | 569 | 880.6 | 686.5 | 569.4 | 515.3 | 1084 |
| smoothness_worst | 569 | 0.1324 | 0.1313 | 0.02283 | 0.1166 | 0.146 |
| compactness_worst | 569 | 0.2543 | 0.2119 | 0.1573 | 0.1472 | 0.3391 |
| concavity_worst | 569 | 0.2722 | 0.2267 | 0.2086 | 0.1145 | 0.3829 |
| concave_points_worst | 569 | 0.1146 | 0.09993 | 0.06573 | 0.06493 | 0.1614 |
| symmetry_worst | 569 | 0.2901 | 0.2822 | 0.06187 | 0.2504 | 0.3179 |
| fractal_dimension_worst | 569 | 0.08395 | 0.08004 | 0.01806 | 0.07146 | 0.09208 |

### What the statistics mean

- **Count:** How many samples had a recorded number for that column.
- **Mean:** The arithmetic average; unusually large or small values can pull it away from the typical value.
- **Median:** The halfway point: half the samples are at or below it, and half are at or above it.
- **Standard deviation:** A typical scale of how far values vary around the mean; larger values indicate more spread.
- **Q1 (25%):** About one-quarter of samples have values at or below this point.
- **Q3 (75%):** About three-quarters of samples have values at or below this point; the middle half lies between Q1 and Q3.

Run `python3 scripts/summary_statistics.py` from the workspace to regenerate this report and `summary_statistics.csv`.
