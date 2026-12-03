import csv
from pathlib import Path

import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler


WORKSPACE = Path(__file__).resolve().parents[1]
DATA_PATH = WORKSPACE / "data.csv"
REPORT_PATH = WORKSPACE / "kmeans_clustering_report.md"
ASSIGNMENTS_PATH = WORKSPACE / "kmeans_cluster_assignments.csv"
SILHOUETTE_PATH = WORKSPACE / "kmeans_silhouette_scores.csv"

FEATURES = [
    "radius_mean",
    "texture_mean",
    "perimeter_mean",
    "area_mean",
    "smoothness_mean",
    "compactness_mean",
    "concavity_mean",
    "concave_points_mean",
    "symmetry_mean",
    "fractal_dimension_mean",
    "radius_se",
    "texture_se",
    "perimeter_se",
    "area_se",
    "smoothness_se",
    "compactness_se",
    "concavity_se",
    "concave_points_se",
    "symmetry_se",
    "fractal_dimension_se",
    "radius_worst",
    "texture_worst",
    "perimeter_worst",
    "area_worst",
    "smoothness_worst",
    "compactness_worst",
    "concavity_worst",
    "concave_points_worst",
    "symmetry_worst",
    "fractal_dimension_worst",
]

with DATA_PATH.open(newline="", encoding="utf-8") as data_file:
    rows = list(csv.reader(data_file))

if not rows or any(len(row) != 32 for row in rows):
    raise ValueError("Expected data.csv to contain 32 fields in every row.")

matrix = np.asarray([[float(value) for value in row[2:]] for row in rows])
scaled_matrix = StandardScaler().fit_transform(matrix)

candidate_scores = []
for cluster_count in range(2, min(9, len(rows))):
    candidate_model = KMeans(
        n_clusters=cluster_count,
        random_state=42,
        n_init=20,
    )
    candidate_labels = candidate_model.fit_predict(scaled_matrix)
    candidate_scores.append(
        (
            cluster_count,
            silhouette_score(scaled_matrix, candidate_labels),
        )
    )

chosen_count, chosen_score = max(candidate_scores, key=lambda item: item[1])
model = KMeans(n_clusters=chosen_count, random_state=42, n_init=20)
cluster_labels = model.fit_predict(scaled_matrix)

with SILHOUETTE_PATH.open("w", newline="", encoding="utf-8") as output_file:
    writer = csv.writer(output_file)
    writer.writerow(["cluster_count", "silhouette_score"])
    writer.writerows(candidate_scores)

with ASSIGNMENTS_PATH.open("w", newline="", encoding="utf-8") as output_file:
    writer = csv.writer(output_file)
    writer.writerow(["id", "diagnosis_for_reference_only", "cluster"])
    for row, label in zip(rows, cluster_labels):
        writer.writerow([row[0], row[1], int(label)])

feature_names = [
    "radius",
    "texture",
    "perimeter",
    "area",
    "smoothness",
    "compactness",
    "concavity",
    "concave points",
    "symmetry",
    "fractal dimension",
    "radius standard error",
    "texture standard error",
    "perimeter standard error",
    "area standard error",
    "smoothness standard error",
    "compactness standard error",
    "concavity standard error",
    "concave-points standard error",
    "symmetry standard error",
    "fractal-dimension standard error",
    "worst radius",
    "worst texture",
    "worst perimeter",
    "worst area",
    "worst smoothness",
    "worst compactness",
    "worst concavity",
    "worst concave points",
    "worst symmetry",
    "worst fractal dimension",
]

overall_means = matrix.mean(axis=0)
overall_stds = matrix.std(axis=0)
report = [
    "# K-means clustering of cell measurements",
    "",
    f"## Chosen number of clusters: {chosen_count}",
    "",
    f"Among the tested choices from 2 through {len(candidate_scores) + 1}, "
    f"{chosen_count} had the highest silhouette score (**{chosen_score:.3f}**). "
    "A higher silhouette score indicates that, on average, samples are "
    "closer to their own cluster than to neighboring clusters. This is a "
    "useful heuristic, not proof that this is the one true number of groups. "
    "The score suggests the groups are distinguishable but not perfectly "
    "separated.",
    "",
    "K-means used all 30 measurement columns after standardizing them so "
    "large-scale measurements (such as area) would not dominate smaller-scale "
    "ones. The ID and diagnosis were not used to form clusters. Diagnosis is "
    "shown below only as a post-clustering reference.",
    "",
    "| Cluster | Samples | Benign | Malignant |",
    "|---:|---:|---:|---:|",
]

cluster_summaries = []
for cluster in range(chosen_count):
    indices = np.flatnonzero(cluster_labels == cluster)
    cluster_rows = [rows[index] for index in indices]
    benign_count = sum(row[1] == "B" for row in cluster_rows)
    malignant_count = sum(row[1] == "M" for row in cluster_rows)
    malignant_percent = 100 * malignant_count / len(indices)
    cluster_means = matrix[indices].mean(axis=0)
    z_offsets = (cluster_means - overall_means) / overall_stds
    strongest_features = np.argsort(np.abs(z_offsets))[::-1][:5]
    distinguishing = [
        (feature_names[index], z_offsets[index])
        for index in strongest_features
    ]
    cluster_summaries.append(
        (
            cluster,
            len(indices),
            benign_count,
            malignant_count,
            malignant_percent,
            distinguishing,
        )
    )
    report.append(
        f"| {cluster} | {len(indices)} | {benign_count} | {malignant_count} "
        f"({malignant_percent:.1f}%) |"
    )

report.extend(["", "## What the groups have in common", ""])
for (
    cluster,
    count,
    benign_count,
    malignant_count,
    malignant_percent,
    distinguishing,
) in cluster_summaries:
    traits = []
    for feature, z_offset in distinguishing:
        direction = "higher" if z_offset > 0 else "lower"
        traits.append(f"{direction} {feature}")
    report.append(
        f"- **Cluster {cluster} ({count} samples):** Its strongest "
        f"differences from the dataset-wide average are {', '.join(traits)}. "
        f"After clustering, it contains {benign_count} benign and "
        f"{malignant_count} malignant samples ({malignant_percent:.1f}% "
        "malignant)."
    )

report.extend(
    [
        "",
        "## How to interpret this",
        "",
        "Each cluster groups samples with broadly similar patterns across "
        "their measurements; the listed features are relative differences "
        "from the overall average, not hard rules that apply to every sample. "
        "K-means always assigns every row to a cluster, even when a row is "
        "between groups. The clusters can change with another dataset, "
        "feature selection, scaling, or random seed, and they are not "
        "diagnoses or proof of biological subtypes.",
        "",
        "The silhouette scores for all tested cluster counts are in "
        "`kmeans_silhouette_scores.csv`; row-by-row assignments are in "
        "`kmeans_cluster_assignments.csv`.",
        "",
        "Run `python3 scripts/kmeans_clustering.py` to regenerate the report "
        "and CSV files.",
    ]
)
REPORT_PATH.write_text("\n".join(report) + "\n", encoding="utf-8")

print(f"Wrote {REPORT_PATH}")
print(f"Wrote {ASSIGNMENTS_PATH}")
print(f"Wrote {SILHOUETTE_PATH}")
