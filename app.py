from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import auc, roc_curve
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


DATA_PATH = Path(__file__).resolve().parent / "data.csv"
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
FEATURE_DESCRIPTIONS = {
    "radius": "the distance from the center of a cell nucleus to its boundary",
    "texture": "variation in gray-level values within the nucleus image",
    "perimeter": "the length of the nucleus boundary",
    "area": "the area enclosed by the nucleus boundary",
    "smoothness": "local variation in the lengths of the nucleus boundary",
    "compactness": "how compact the nucleus shape is, based on its boundary and area",
    "concavity": "how strongly parts of the nucleus boundary curve inward",
    "concave_points": "the number of inward-curving parts of the nucleus boundary",
    "symmetry": "how symmetrical the nucleus shape is",
    "fractal_dimension": "the complexity of the nucleus boundary",
}
COLUMNS = ["id", "diagnosis"] + [
    f"{feature}_{suffix}"
    for suffix in ("mean", "se", "worst")
    for feature in FEATURES
]
STATISTICS = {
    "Mean": lambda values: values.mean(),
    "Median": lambda values: values.median(),
    "Standard deviation": lambda values: values.std(),
    "Minimum": lambda values: values.min(),
    "Maximum": lambda values: values.max(),
}
STATISTIC_HELP = {
    "Mean": "The average value.",
    "Median": "The middle value when samples are ordered.",
    "Standard deviation": "How spread out values are around their average.",
    "Minimum": "The smallest observed value.",
    "Maximum": "The largest observed value.",
}
COLORS = {"B": "#167D7A", "M": "#E87568"}
EXTRA_PLOTS = [
    "Box plot by diagnosis",
    "Scatter plot",
    "Correlation heatmap",
    "PCA cluster plot",
    "ROC curve",
]


def display_variable(column):
    feature, suffix = column.rsplit("_", 1)
    suffix_label = {
        "mean": "Mean",
        "se": "Standard error",
        "worst": "Worst",
    }[suffix]
    return f"{feature.replace('_', ' ').title()} - {suffix_label}"


def describe_distribution(values):
    skew = values.skew()
    if skew > 0.5:
        shape = "right-skewed, with a longer tail toward larger values"
    elif skew < -0.5:
        shape = "left-skewed, with a longer tail toward smaller values"
    else:
        shape = "fairly balanced by its skewness measure"
    return shape, skew


def describe_correlation(value):
    if abs(value) < 0.2:
        return "There is no clear pattern of the two measurements moving together."
    strength = (
        "strong" if abs(value) >= 0.7 else "moderate" if abs(value) >= 0.4 else "weak"
    )
    direction = (
        "they tend to rise together"
        if value > 0
        else "one tends to be higher when the other is lower"
    )
    return f"There is a rough {strength} pattern: {direction}."


def summarize_values(values):
    return {
        "Count": int(values.count()),
        "Mean": values.mean(),
        "Median": values.median(),
        "Standard deviation": values.std(),
        "Minimum": values.min(),
        "Q1 (25%)": values.quantile(0.25),
        "Q3 (75%)": values.quantile(0.75),
        "Maximum": values.max(),
    }


@st.cache_data
def load_data():
    data = pd.read_csv(DATA_PATH, header=None, names=COLUMNS)
    if data.shape[1] != 32 or data.isna().any().any():
        raise ValueError("data.csv should have 32 complete columns in every row.")
    if not set(data["diagnosis"].unique()).issubset({"B", "M"}):
        raise ValueError("Diagnosis values should be B or M.")
    return data


@st.cache_data
def get_pca_cluster_data():
    data = load_data()
    scaled = StandardScaler().fit_transform(data[COLUMNS[2:]])
    cluster_labels = KMeans(
        n_clusters=2,
        random_state=42,
        n_init=20,
    ).fit_predict(scaled)
    pca = PCA(n_components=2)
    coordinates = pca.fit_transform(scaled)
    projection = pd.DataFrame(
        {
            "PC1": coordinates[:, 0],
            "PC2": coordinates[:, 1],
            "Cluster": cluster_labels,
            "diagnosis": data["diagnosis"],
        }
    )
    return projection, pca.explained_variance_ratio_


@st.cache_data
def get_roc_data():
    data = load_data()
    X_train, X_test, y_train, y_test = train_test_split(
        data[COLUMNS[2:]],
        data["diagnosis"],
        test_size=0.2,
        random_state=42,
        stratify=data["diagnosis"],
    )
    model = make_pipeline(
        StandardScaler(),
        LogisticRegression(max_iter=5000, random_state=42),
    )
    model.fit(X_train, y_train)
    malignant_index = list(model.classes_).index("M")
    probabilities = model.predict_proba(X_test)[:, malignant_index]
    false_positive_rate, true_positive_rate, _ = roc_curve(
        y_test,
        probabilities,
        pos_label="M",
    )
    return (
        false_positive_rate,
        true_positive_rate,
        auc(false_positive_rate, true_positive_rate),
    )


st.set_page_config(page_title="Cell measurements explorer", page_icon="🔎")
st.title("Explore Breast-Cell Measurements")
st.write(
    "This dataset describes **569 cell samples**. Each row is one sample, "
    "with a diagnosis and measurements of cell size and shape. Use the three "
    "choices below to explore the numbers and charts."
)
st.info(
    "For learning and data exploration only; this dashboard is not a "
    "diagnostic or medical tool."
)

with st.expander("New to these data? Start here"):
    st.markdown(
        "- **Diagnosis:** `B` means benign and `M` means malignant.\n"
        "- **Mean:** the average value for a measurement.\n"
        "- **SE (standard error):** an estimate of how precisely the average "
        "measurement is known.\n"
        "- **Worst:** the largest or most extreme recorded value; it does "
        "not mean a bad outcome.\n"
        "- The ID identifies a sample; it is not a measurement."
    )

data = load_data()
controls = st.columns(3)
selected_variable = controls[0].selectbox(
    "1. Measurement",
    COLUMNS[2:],
    format_func=display_variable,
    help="Choose one of the 30 cell measurements.",
)
selected_statistic = controls[1].selectbox(
    "2. Summary statistic",
    list(STATISTICS),
    help="Choose how to summarize the selected measurement.",
)
diagnosis_filter = controls[2].selectbox(
    "3. Diagnosis group",
    ["All diagnoses", "Benign (B)", "Malignant (M)"],
    help="Choose which diagnosis group to include in both charts and the table.",
)
st.caption(STATISTIC_HELP[selected_statistic])
selected_extra_plots = st.multiselect(
    "Additional plots",
    EXTRA_PLOTS,
    help="Choose any extra plots to add below the main charts.",
)

if diagnosis_filter == "All diagnoses":
    filtered = data
else:
    selected_diagnosis = {"Benign (B)": "B", "Malignant (M)": "M"}[
        diagnosis_filter
    ]
    filtered = data[data["diagnosis"] == selected_diagnosis]

display_label = display_variable(selected_variable)
selected_value = STATISTICS[selected_statistic](filtered[selected_variable])
filter_label = {
    "All diagnoses": "all diagnoses",
    "Benign (B)": "benign samples (B)",
    "Malignant (M)": "malignant samples (M)",
}[diagnosis_filter]
feature, suffix = selected_variable.rsplit("_", 1)
suffix_descriptions = {
    "mean": "the average value of this feature for the sample",
    "se": "the standard error, which describes the precision of the estimated feature value",
    "worst": "a summary of the most extreme recorded values for this feature",
}
variable_values = filtered[selected_variable]
distribution_shape, skewness = describe_distribution(variable_values)

st.subheader(f"What does {display_label} measure?")
st.write(
    f"It describes {FEATURE_DESCRIPTIONS[feature]}. The **{suffix}** part "
    f"means {suffix_descriptions[suffix]}. It is stored as a numeric, "
    "decimal-valued measurement, not as a diagnosis category or a raw event "
    "count (the usual setting for a Poisson model). For the current selection "
    f"({filter_label}; n={len(variable_values)}), values range from "
    f"**{variable_values.min():.3g}** to **{variable_values.max():.3g}**. "
    f"The values look **{distribution_shape}** (sample skewness "
    f"{skewness:.2f}); this is a quick shape description, not proof of a "
    "normal distribution."
)
st.caption(
    "For analysis, inspect the histogram for outliers or multiple peaks. "
    "Use the mean and standard deviation for roughly symmetric data, or the "
    "median and quartiles when it is skewed. To compare diagnoses, consider "
    "a Welch t-test for means after checking independence; use a robust or "
    "rank-based comparison if strong skew or outliers are influential. For "
    "relationships with another measurement, inspect a scatterplot before "
    "using Pearson correlation."
)

st.subheader("At a glance")
st.caption(
    f"These numbers reflect: **{display_label}**, using the "
    f"**{selected_statistic.lower()}**, for **{filter_label}**."
)
metric_columns = st.columns(4)
metric_columns[0].metric("Samples shown", f"{len(filtered):,}")
metric_columns[1].metric(
    f"{selected_statistic} of selected measurement",
    f"{selected_value:.3g}",
)
metric_columns[2].metric(
    "Benign samples",
    f"{(filtered['diagnosis'] == 'B').sum():,}",
)
metric_columns[3].metric(
    "Malignant samples",
    f"{(filtered['diagnosis'] == 'M').sum():,}",
)

chart_columns = st.columns(2)

with chart_columns[0]:
    st.subheader("1. How are the values distributed?")
    st.caption(
        f"Each bar counts samples in a range of **{display_label}**. "
        "A taller bar means more samples fall in that range."
    )
    figure, axis = plt.subplots(figsize=(6, 4), facecolor="#FAF9F6")
    axis.set_facecolor("#FFFFFF")
    axis.hist(
        filtered[selected_variable],
        bins=20,
        color=COLORS["B"],
        edgecolor="white",
    )
    axis.set_xlabel(display_label)
    axis.set_ylabel("Number of samples")
    axis.grid(axis="y", alpha=0.2, color="#607477")
    figure.tight_layout()
    st.pyplot(figure)
    plt.close(figure)
    if skewness > 0.5:
        distribution_interpretation = (
            "Most values are toward the lower end, with a tail of larger values."
        )
    elif skewness < -0.5:
        distribution_interpretation = (
            "Most values are toward the higher end, with a tail of smaller values."
        )
    else:
        distribution_interpretation = (
            "Values are fairly balanced, though that does not prove they follow "
            "a normal distribution."
        )
    st.markdown(
        "**Interpretation:** "
        f"{distribution_interpretation} For these samples, the average is "
        f"{variable_values.mean():.3g} and the middle value is "
        f"{variable_values.median():.3g}. A gap between them can happen when "
        "some unusually high or low values pull the average."
    )

with chart_columns[1]:
    st.subheader("2. How does the chosen statistic compare?")
    if diagnosis_filter == "All diagnoses":
        st.caption(
            f"Each bar shows the **{selected_statistic.lower()}** of "
            f"**{display_label}** for one diagnosis group."
        )
    else:
        st.caption(
            f"Only **{diagnosis_filter}** is selected, so this chart shows "
            "one bar. Choose All diagnoses to compare both groups."
        )
    figure, axis = plt.subplots(figsize=(6, 4), facecolor="#FAF9F6")
    axis.set_facecolor("#FFFFFF")
    group_values = []
    group_labels = []
    group_colors = []
    for diagnosis, label in (("B", "Benign"), ("M", "Malignant")):
        group = filtered[filtered["diagnosis"] == diagnosis]
        if not group.empty:
            group_values.append(STATISTICS[selected_statistic](group[selected_variable]))
            group_labels.append(label)
            group_colors.append(COLORS[diagnosis])
    bars = axis.bar(group_labels, group_values, color=group_colors)
    axis.set_xlabel("Diagnosis group")
    axis.set_ylabel(selected_statistic)
    axis.grid(alpha=0.2, color="#607477")
    axis.set_axisbelow(True)
    for bar, value in zip(bars, group_values):
        axis.annotate(
            f"{value:.3g}",
            (bar.get_x() + bar.get_width() / 2, bar.get_height()),
            xytext=(0, 4),
            textcoords="offset points",
            ha="center",
        )
    figure.tight_layout()
    st.pyplot(figure)
    plt.close(figure)
    if len(group_values) == 2:
        difference = group_values[1] - group_values[0]
        if difference == 0:
            interpretation = (
                f"The {selected_statistic.lower()} is the same in both groups "
                f"({group_values[0]:.3g})."
            )
        else:
            interpretation = (
                f"The {selected_statistic.lower()} is {group_values[0]:.3g} for "
                f"benign samples and {group_values[1]:.3g} for malignant "
                f"samples; it is {abs(difference):.3g} "
                f"{'higher' if difference > 0 else 'lower'} for malignant."
            )
        st.markdown(
            f"**Interpretation:** {interpretation} for **{display_label}** "
            "in this dataset. This describes the samples; it does not explain "
            "why the groups differ."
        )
    else:
        st.markdown(
            "**Interpretation:** The bar is the selected statistic for the "
            "one diagnosis group currently shown; choose All diagnoses to "
            "compare groups."
        )

if selected_extra_plots:
    st.subheader("Additional plots")

if "Box plot by diagnosis" in selected_extra_plots:
    st.markdown(f"#### Compare {display_label} between diagnoses")
    st.caption(
        "The box shows the middle half of the values; the line inside is the "
        "median. Points beyond the whiskers are potential outliers, not "
        "automatically errors."
    )
    figure, axis = plt.subplots(figsize=(8, 4), facecolor="#FAF9F6")
    axis.set_facecolor("#FFFFFF")
    box_values = []
    box_labels = []
    box_colors = []
    box_summaries = []
    for diagnosis, label in (("B", "Benign"), ("M", "Malignant")):
        group = filtered.loc[filtered["diagnosis"] == diagnosis, selected_variable]
        if not group.empty:
            box_values.append(group)
            box_labels.append(f"{label} (n={len(group)})")
            box_colors.append(COLORS[diagnosis])
            box_summaries.append(
                (label, group.median(), group.quantile(0.25), group.quantile(0.75))
            )
    boxes = axis.boxplot(
        box_values,
        tick_labels=box_labels,
        patch_artist=True,
        medianprops={"color": "#26383B", "linewidth": 2},
    )
    for box, color in zip(boxes["boxes"], box_colors):
        box.set_facecolor(color)
    axis.set_ylabel(display_label)
    axis.grid(axis="y", alpha=0.2, color="#607477")
    figure.tight_layout()
    st.pyplot(figure)
    plt.close(figure)
    if len(box_summaries) == 2:
        benign_summary, malignant_summary = box_summaries
        median_difference = malignant_summary[1] - benign_summary[1]
        overlap = max(benign_summary[2], malignant_summary[2]) <= min(
            benign_summary[3], malignant_summary[3]
        )
        overlap_text = (
            "The middle ranges overlap."
            if overlap
            else "The middle ranges do not overlap."
        )
        median_text = (
            "Both groups have the same middle value."
            if median_difference == 0
            else f"The middle value is {abs(median_difference):.3g} higher for "
            f"{'malignant' if median_difference > 0 else 'benign'} samples."
        )
        st.markdown(
            f"**Interpretation:** {median_text} "
            f"(benign: {benign_summary[1]:.3g}; malignant: "
            f"{malignant_summary[1]:.3g}). {overlap_text} This summarizes "
            "these samples and does not by itself establish a reliable "
            "way to diagnose a new sample."
        )
    else:
        label, median, q1, q3 = box_summaries[0]
        st.markdown(
            f"**Interpretation:** For the selected {label.lower()} samples, "
            f"the middle value is {median:.3g}; the middle half runs from "
            f"{q1:.3g} to {q3:.3g}. Choose All diagnoses to compare both "
            "groups."
        )

if "Scatter plot" in selected_extra_plots:
    secondary_variables = [
        column for column in COLUMNS[2:] if column != selected_variable
    ]
    selected_y_variable = st.selectbox(
        "Scatter plot vertical axis",
        secondary_variables,
        format_func=display_variable,
        help="Choose a second measurement to compare with the selected one.",
    )
    st.markdown(
        f"#### Relationship between {display_label} and "
        f"{display_variable(selected_y_variable)}"
    )
    st.caption(
        "Each dot is one sample. Look for an upward or downward pattern; "
        "a pattern does not prove that one measurement causes the other."
    )
    figure, axis = plt.subplots(figsize=(8, 5), facecolor="#FAF9F6")
    axis.set_facecolor("#FFFFFF")
    for diagnosis, label in (("B", "Benign"), ("M", "Malignant")):
        group = filtered[filtered["diagnosis"] == diagnosis]
        if not group.empty:
            axis.scatter(
                group[selected_variable],
                group[selected_y_variable],
                color=COLORS[diagnosis],
                label=label,
                alpha=0.7,
                s=26,
            )
    axis.set_xlabel(display_label)
    axis.set_ylabel(display_variable(selected_y_variable))
    axis.legend(title="Diagnosis")
    axis.grid(alpha=0.2, color="#607477")
    figure.tight_layout()
    st.pyplot(figure)
    plt.close(figure)
    correlation = filtered[selected_variable].corr(filtered[selected_y_variable])
    st.markdown(
        "**Interpretation:** Across the displayed samples, "
        f"Pearson correlation is **{correlation:.2f}**. "
        f"{describe_correlation(correlation)} The colors separate diagnosis "
        "groups. A pattern here does not show that one measurement causes "
        "the other."
    )

if "Correlation heatmap" in selected_extra_plots:
    st.markdown("#### How the mean measurements move together")
    st.caption(
        "Red means two measurements tend to rise together; blue means one "
        "tends to rise as the other falls. This shows association, not cause."
    )
    mean_columns = [f"{feature}_mean" for feature in FEATURES]
    correlations = filtered[mean_columns].corr()
    short_labels = [feature.replace("_", " ").title() for feature in FEATURES]
    figure, axis = plt.subplots(figsize=(9, 7), facecolor="#FAF9F6")
    image = axis.imshow(correlations, cmap="coolwarm", vmin=-1, vmax=1)
    axis.set_xticks(range(len(short_labels)), short_labels, rotation=45, ha="right")
    axis.set_yticks(range(len(short_labels)), short_labels)
    axis.set_title("Correlation of mean measurements")
    for row_index in range(len(short_labels)):
        for column_index in range(len(short_labels)):
            value = correlations.iloc[row_index, column_index]
            axis.text(
                column_index,
                row_index,
                f"{value:.2f}",
                ha="center",
                va="center",
                fontsize=7,
                color="white" if abs(value) > 0.65 else "#26383B",
            )
    figure.colorbar(image, ax=axis, label="Pearson correlation")
    figure.tight_layout()
    st.pyplot(figure)
    plt.close(figure)
    pair_correlations = [
        (correlations.iloc[row_index, column_index], short_labels[row_index], short_labels[column_index])
        for row_index in range(len(short_labels))
        for column_index in range(row_index + 1, len(short_labels))
    ]
    strongest_positive = max(pair_correlations, key=lambda pair: pair[0])
    strongest_negative = min(pair_correlations, key=lambda pair: pair[0])
    negative_description = (
        "the most opposite-moving pair"
        if strongest_negative[0] < 0
        else "the least-related pair"
    )
    st.markdown(
        "**Interpretation:** In this selection, **"
        f"{strongest_positive[1]} and {strongest_positive[2]}** move most "
        f"closely together (r = {strongest_positive[0]:.2f}). "
        f"{negative_description.capitalize()} is **{strongest_negative[1]} "
        f"and {strongest_negative[2]}** (r = {strongest_negative[0]:.2f}). "
        "This describes which measurements change together; it does not "
        "show that one causes the other."
    )

if "PCA cluster plot" in selected_extra_plots:
    st.markdown("#### Samples grouped by similarity (PCA view)")
    st.caption(
        "K-means assigns samples to two groups using all 30 standardized "
        "measurements. PCA compresses those measurements into two axes for "
        "display, so some detail is lost. The diagnosis filter only hides or "
        "shows points; it does not change the clusters."
    )
    projection, explained_variance = get_pca_cluster_data()
    if diagnosis_filter != "All diagnoses":
        projection = projection[
            projection["diagnosis"] == selected_diagnosis
        ]
    figure, axis = plt.subplots(figsize=(8, 5), facecolor="#FAF9F6")
    axis.set_facecolor("#FFFFFF")
    cluster_colors = {0: "#167D7A", 1: "#E87568"}
    for cluster in sorted(projection["Cluster"].unique()):
        group = projection[projection["Cluster"] == cluster]
        axis.scatter(
            group["PC1"],
            group["PC2"],
            color=cluster_colors[int(cluster)],
            label=f"Cluster {int(cluster) + 1}",
            alpha=0.7,
            s=26,
        )
    axis.set_xlabel(f"Principal component 1 ({explained_variance[0]:.1%} of variation)")
    axis.set_ylabel(f"Principal component 2 ({explained_variance[1]:.1%} of variation)")
    axis.legend(title="K-means group")
    axis.grid(alpha=0.2, color="#607477")
    figure.tight_layout()
    st.pyplot(figure)
    plt.close(figure)
    cluster_counts = projection["Cluster"].value_counts().sort_index()
    cluster_summary = ", ".join(
        f"Cluster {int(cluster) + 1}: {count} samples"
        for cluster, count in cluster_counts.items()
    )
    st.markdown(
        "**Interpretation:** This view shows "
        f"{cluster_summary}. Nearby points have more similar measurements. "
        "The colors mark computer-created groups, not diagnoses, and the "
        "two-axis view leaves out some detail from the original measurements."
    )

if "ROC curve" in selected_extra_plots:
    st.markdown("#### How the diagnosis model separates the two groups")
    st.caption(
        "This ROC curve evaluates logistic regression on a held-out test set "
        "from the full dataset, regardless of the diagnosis filter. A curve "
        "closer to the top-left indicates better separation; it is not a "
        "medical performance guarantee."
    )
    false_positive_rate, true_positive_rate, roc_auc = get_roc_data()
    figure, axis = plt.subplots(figsize=(8, 5), facecolor="#FAF9F6")
    axis.set_facecolor("#FFFFFF")
    axis.plot(
        false_positive_rate,
        true_positive_rate,
        color=COLORS["B"],
        linewidth=2,
        label=f"Logistic regression (AUC = {roc_auc:.3f})",
    )
    axis.plot([0, 1], [0, 1], color="#7B8587", linestyle="--", label="Chance")
    axis.set_xlabel("False positive rate")
    axis.set_ylabel("True positive rate")
    axis.set_xlim(0, 1)
    axis.set_ylim(0, 1.02)
    axis.legend()
    axis.grid(alpha=0.2, color="#607477")
    figure.tight_layout()
    st.pyplot(figure)
    plt.close(figure)
    st.markdown(
        f"**Interpretation:** The AUC is **{roc_auc:.3f}**. On this held-out "
        "test set, that means the model ranked a randomly chosen malignant "
        "sample above a randomly chosen benign sample about "
        f"**{roc_auc:.1%}** of the time. This is not the percent of all "
        "predictions that are correct, and it does not guarantee performance "
        "on new patients."
    )

st.divider()
if st.checkbox("Show detailed summary statistics table"):
    st.subheader(f"Detailed summary for {display_label}")
    st.caption(
        "The Overall row summarizes every sample currently shown; the other "
        "rows break that same selection out by diagnosis. Count is the number "
        "of samples. Q1 and Q3 are the 25th and 75th percentiles, so the "
        "middle half of values lies between them."
    )
    summary_rows = [
        {
            "Diagnosis": "Overall",
            **summarize_values(filtered[selected_variable]),
        }
    ]
    for diagnosis, label in (("B", "Benign"), ("M", "Malignant")):
        group_values = filtered.loc[
            filtered["diagnosis"] == diagnosis, selected_variable
        ]
        if not group_values.empty:
            summary_rows.append(
                {"Diagnosis": label, **summarize_values(group_values)}
            )
    summary_table = pd.DataFrame(summary_rows).set_index("Diagnosis")
    st.dataframe(
        summary_table.round(3),
        width="stretch",
    )
