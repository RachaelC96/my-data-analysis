# K-means clustering of cell measurements

## Chosen number of clusters: 2

Among the tested choices from 2 through 8, 2 had the highest silhouette score (**0.345**). A higher silhouette score indicates that, on average, samples are closer to their own cluster than to neighboring clusters. This is a useful heuristic, not proof that this is the one true number of groups. The score suggests the groups are distinguishable but not perfectly separated.

K-means used all 30 measurement columns after standardizing them so large-scale measurements (such as area) would not dominate smaller-scale ones. The ID and diagnosis were not used to form clusters. Diagnosis is shown below only as a post-clustering reference.

| Cluster | Samples | Benign | Malignant |
|---:|---:|---:|---:|
| 0 | 189 | 14 | 175 (92.6%) |
| 1 | 380 | 343 | 37 (9.7%) |

## What the groups have in common

- **Cluster 0 (189 samples):** Its strongest differences from the dataset-wide average are higher concave points, higher worst concave points, higher concavity, higher worst perimeter, higher worst concavity. After clustering, it contains 14 benign and 175 malignant samples (92.6% malignant).
- **Cluster 1 (380 samples):** Its strongest differences from the dataset-wide average are lower concave points, lower worst concave points, lower concavity, lower worst perimeter, lower worst concavity. After clustering, it contains 343 benign and 37 malignant samples (9.7% malignant).

## How to interpret this

Each cluster groups samples with broadly similar patterns across their measurements; the listed features are relative differences from the overall average, not hard rules that apply to every sample. K-means always assigns every row to a cluster, even when a row is between groups. The clusters can change with another dataset, feature selection, scaling, or random seed, and they are not diagnoses or proof of biological subtypes.

The silhouette scores for all tested cluster counts are in `kmeans_silhouette_scores.csv`; row-by-row assignments are in `kmeans_cluster_assignments.csv`.

Run `python3 scripts/kmeans_clustering.py` to regenerate the report and CSV files.
