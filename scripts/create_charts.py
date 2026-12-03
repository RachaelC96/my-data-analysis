import csv
import statistics

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


DATA_PATH = "/workspaces/my-data-analysis/data.csv"
OUTPUT_DIR = "/workspaces/my-data-analysis"

FEATURES = [
    "radius",
    "texture",
    "perimeter",
    "area",
    "smoothness",
    "compactness",
    "concavity",
    "concave_points",
    "symmetry",
    "fractal_dimension",
]


with open(DATA_PATH, newline="", encoding="utf-8") as data_file:
    rows = list(csv.reader(data_file))

# Chart: radius mean histogram
radius_values = [float(row[2]) for row in rows]
radius_mean = statistics.mean(radius_values)
radius_median = statistics.median(radius_values)

fig, ax = plt.subplots(figsize=(9, 5.5))
ax.hist(
    radius_values,
    bins=30,
    edgecolor="black",
    linewidth=0.5,
    color="#4C78A8",
)
ax.axvline(
    radius_mean,
    color="#E45756",
    linestyle="--",
    linewidth=2,
    label=f"Mean: {radius_mean:.2f}",
)
ax.axvline(
    radius_median,
    color="#F0A202",
    linestyle=":",
    linewidth=2,
    label=f"Median: {radius_median:.2f}",
)
ax.set_title("Distribution of Mean Cell Radius", fontsize=15)
ax.set_xlabel("Mean radius")
ax.set_ylabel("Number of samples")
ax.grid(axis="y", alpha=0.2)
ax.legend()
fig.tight_layout()
fig.savefig(
    f"{OUTPUT_DIR}/radius_mean_histogram.png",
    dpi=150,
    bbox_inches="tight",
)
plt.close(fig)

diagnosis_counts = {
    "Benign (B)": sum(row[1] == "B" for row in rows),
    "Malignant (M)": sum(row[1] == "M" for row in rows),
}

# Chart 1: diagnosis counts
fig, ax = plt.subplots(figsize=(8, 5.5))
labels = list(diagnosis_counts)
values = list(diagnosis_counts.values())
bars = ax.bar(labels, values, color=["#59A14F", "#E15759"], width=0.62)
ax.set_title("Number of Samples by Diagnosis", fontsize=15)
ax.set_xlabel("Diagnosis")
ax.set_ylabel("Number of samples")
ax.grid(axis="y", alpha=0.2)
ax.set_ylim(0, max(values) * 1.16)

for bar, value in zip(bars, values):
    ax.text(
        bar.get_x() + bar.get_width() / 2,
        value + 8,
        str(value),
        ha="center",
        va="bottom",
        fontsize=11,
        fontweight="bold",
    )

fig.tight_layout()
fig.savefig(
    f"{OUTPUT_DIR}/diagnosis_counts.png",
    dpi=150,
    bbox_inches="tight",
)
plt.close(fig)

# Chart 2: mean radius by diagnosis
radius_by_diagnosis = {"Benign (B)": [], "Malignant (M)": []}
for row in rows:
    diagnosis = row[1].strip().upper()
    if diagnosis == "B":
        radius_by_diagnosis["Benign (B)"].append(float(row[2]))
    elif diagnosis == "M":
        radius_by_diagnosis["Malignant (M)"].append(float(row[2]))

labels = list(radius_by_diagnosis)
groups = [radius_by_diagnosis[label] for label in labels]
if any(len(group) == 0 for group in groups):
    raise RuntimeError("A diagnosis group is empty.")

fig, ax = plt.subplots(figsize=(9, 6))
boxes = ax.boxplot(
    groups,
    tick_labels=[
        f"{label}\n(n={len(radius_by_diagnosis[label])})"
        for label in labels
    ],
    patch_artist=True,
    widths=0.58,
    medianprops={"color": "#222222", "linewidth": 2},
    flierprops={
        "marker": "o",
        "markerfacecolor": "none",
        "markeredgecolor": "#555555",
        "markersize": 5,
    },
)

for patch, color in zip(boxes["boxes"], ["#59A14F", "#E15759"]):
    patch.set_facecolor(color)

means = [statistics.mean(group) for group in groups]
ax.scatter(
    [1, 2],
    means,
    marker="D",
    s=55,
    color="#F0A202",
    edgecolor="#333333",
    zorder=4,
    label="Mean",
)

ax.set_title("Mean Radius Compared by Diagnosis", fontsize=16)
ax.set_xlabel("Diagnosis")
ax.set_ylabel("Mean radius")
ax.set_ylim(5, 30)
ax.grid(axis="y", alpha=0.25)
ax.legend(loc="upper left")

for x, mean in zip([1, 2], means):
    ax.annotate(
        f"{mean:.2f}",
        (x, mean),
        xytext=(0, 10),
        textcoords="offset points",
        ha="center",
        fontsize=9,
        fontweight="bold",
    )

fig.tight_layout()
fig.savefig(
    f"{OUTPUT_DIR}/radius_by_diagnosis_fixed.png",
    dpi=150,
    bbox_inches="tight",
)
plt.close(fig)

# Chart 3: correlation heatmap for mean measurements
mean_values = {
    feature: [float(row[index + 2]) for row in rows]
    for index, feature in enumerate(FEATURES)
}

correlations = []
sample_count = len(rows)
for feature_a in FEATURES:
    correlation_row = []
    values_a = mean_values[feature_a]
    mean_a = sum(values_a) / sample_count
    for feature_b in FEATURES:
        values_b = mean_values[feature_b]
        mean_b = sum(values_b) / sample_count
        covariance = sum(
            (value_a - mean_a) * (value_b - mean_b)
            for value_a, value_b in zip(values_a, values_b)
        )
        variance_a = sum((value - mean_a) ** 2 for value in values_a)
        variance_b = sum((value - mean_b) ** 2 for value in values_b)
        correlation_row.append(covariance / (variance_a * variance_b) ** 0.5)
    correlations.append(correlation_row)

display_labels = [
    "Radius",
    "Texture",
    "Perimeter",
    "Area",
    "Smoothness",
    "Compactness",
    "Concavity",
    "Concave points",
    "Symmetry",
    "Fractal dimension",
]

fig, ax = plt.subplots(figsize=(9, 8))
image = ax.imshow(correlations, cmap="coolwarm", vmin=-1, vmax=1)
ax.set_xticks(range(len(display_labels)), display_labels, rotation=45, ha="right")
ax.set_yticks(range(len(display_labels)), display_labels)
ax.set_title("How Mean Measurements Move Together", fontsize=15, pad=14)

for row_index in range(len(display_labels)):
    for column_index in range(len(display_labels)):
        correlation = correlations[row_index][column_index]
        ax.text(
            column_index,
            row_index,
            f"{correlation:.2f}",
            ha="center",
            va="center",
            fontsize=7,
            color="white" if abs(correlation) > 0.65 else "black",
        )

fig.colorbar(image, ax=ax, label="Correlation")
fig.tight_layout()
fig.savefig(
    f"{OUTPUT_DIR}/mean_measurement_correlations.png",
    dpi=150,
    bbox_inches="tight",
)
plt.close(fig)

print("Created charts in:", OUTPUT_DIR)
