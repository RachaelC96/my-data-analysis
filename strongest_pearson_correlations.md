# Strongest Pearson correlations

Calculated from 569 samples and all 30 measurement columns. The ID is excluded because it is an arbitrary identifier, and diagnosis is excluded because it is categorical.

Pairs are ranked by absolute Pearson correlation, so both strong positive and negative relationships can appear.

| Rank | Column 1 | Column 2 | Pearson r | Direction |
|---:|---|---|---:|---|
| 1 | radius_mean | perimeter_mean | 0.9979 | positive (move together) |
| 2 | radius_worst | perimeter_worst | 0.9937 | positive (move together) |
| 3 | radius_mean | area_mean | 0.9874 | positive (move together) |
| 4 | perimeter_mean | area_mean | 0.9865 | positive (move together) |
| 5 | radius_worst | area_worst | 0.9840 | positive (move together) |
| 6 | perimeter_worst | area_worst | 0.9776 | positive (move together) |
| 7 | radius_se | perimeter_se | 0.9728 | positive (move together) |
| 8 | perimeter_mean | perimeter_worst | 0.9704 | positive (move together) |
| 9 | radius_mean | radius_worst | 0.9695 | positive (move together) |
| 10 | perimeter_mean | radius_worst | 0.9695 | positive (move together) |

## Correlation is not cause and effect

Pearson correlation describes how two measurements vary together; it does not show that one measurement causes the other. Both may be associated with another factor, the relationship may be coincidental or specific to this dataset, or the direction of influence may be unclear. These are sample-level associations, not proof of cause.

The full ranking of all 435 measurement-column pairs is in `pearson_correlations.csv`.

Run `python3 scripts/pearson_correlations.py` from the workspace to regenerate these outputs.
