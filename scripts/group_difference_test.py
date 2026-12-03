import csv
import statistics
from pathlib import Path

from scipy import stats


WORKSPACE = Path(__file__).resolve().parents[1]
DATA_PATH = WORKSPACE / "data.csv"
CSV_OUTPUT = WORKSPACE / "group_difference_test.csv"
REPORT_OUTPUT = WORKSPACE / "group_difference_test.md"

GROUP_COLUMN = "diagnosis"
NUMERIC_COLUMN = "radius_mean"
GROUP_COLUMN_INDEX = 1
NUMERIC_COLUMN_INDEX = 2

with DATA_PATH.open(newline="", encoding="utf-8") as data_file:
    rows = list(csv.reader(data_file))

if not rows or any(len(row) != 32 for row in rows):
    raise ValueError("Expected data.csv to contain 32 fields in every row.")

values_by_group = {}
for row in rows:
    group = row[GROUP_COLUMN_INDEX].strip()
    values_by_group.setdefault(group, []).append(float(row[NUMERIC_COLUMN_INDEX]))

if len(values_by_group) < 2:
    raise ValueError("At least two groups are required for a group comparison.")

group_names = sorted(values_by_group)
group_summaries = {
    name: {
        "count": len(values_by_group[name]),
        "mean": statistics.mean(values_by_group[name]),
        "standard_deviation": statistics.stdev(values_by_group[name]),
    }
    for name in group_names
}

if len(group_names) == 2:
    test_name = "Welch's two-sided independent-samples t-test"
    first, second = group_names
    test_result = stats.ttest_ind(
        values_by_group[first],
        values_by_group[second],
        equal_var=False,
        alternative="two-sided",
    )
    statistic = float(test_result.statistic)
    p_value = float(test_result.pvalue)

    mean_difference = (
        group_summaries[first]["mean"] - group_summaries[second]["mean"]
    )
    standard_error = (
        group_summaries[first]["standard_deviation"] ** 2
        / group_summaries[first]["count"]
        + group_summaries[second]["standard_deviation"] ** 2
        / group_summaries[second]["count"]
    ) ** 0.5
    variance_a = (
        group_summaries[first]["standard_deviation"] ** 2
        / group_summaries[first]["count"]
    )
    variance_b = (
        group_summaries[second]["standard_deviation"] ** 2
        / group_summaries[second]["count"]
    )
    degrees_freedom = (variance_a + variance_b) ** 2 / (
        variance_a**2 / (group_summaries[first]["count"] - 1)
        + variance_b**2 / (group_summaries[second]["count"] - 1)
    )
    critical_value = stats.t.ppf(0.975, degrees_freedom)
    confidence_interval = (
        mean_difference - critical_value * standard_error,
        mean_difference + critical_value * standard_error,
    )
else:
    test_name = "One-way ANOVA"
    test_result = stats.f_oneway(
        *(values_by_group[name] for name in group_names)
    )
    statistic = float(test_result.statistic)
    p_value = float(test_result.pvalue)
    degrees_freedom = (len(group_names) - 1, len(rows) - len(group_names))
    mean_difference = None
    confidence_interval = None

if p_value < 0.05:
    conclusion = (
        "The result is statistically significant at the 0.05 level: these "
        "data provide evidence that the group means are not all equal."
    )
else:
    conclusion = (
        "The result is not statistically significant at the 0.05 level: "
        "these data do not provide clear evidence of a difference in group means."
    )

with CSV_OUTPUT.open("w", newline="", encoding="utf-8") as output_file:
    fieldnames = [
        "numeric_column",
        "group_column",
        "test",
        "group",
        "count",
        "mean",
        "standard_deviation",
        "test_statistic",
        "degrees_of_freedom",
        "p_value",
        "mean_difference_first_minus_second",
        "mean_difference_ci_95_low",
        "mean_difference_ci_95_high",
    ]
    writer = csv.DictWriter(output_file, fieldnames=fieldnames)
    writer.writeheader()
    for group in group_names:
        summary = group_summaries[group]
        writer.writerow(
            {
                "numeric_column": NUMERIC_COLUMN,
                "group_column": GROUP_COLUMN,
                "test": test_name,
                "group": group,
                "count": summary["count"],
                "mean": summary["mean"],
                "standard_deviation": summary["standard_deviation"],
                "test_statistic": statistic,
                "degrees_of_freedom": degrees_freedom,
                "p_value": p_value,
                "mean_difference_first_minus_second": mean_difference,
                "mean_difference_ci_95_low": (
                    confidence_interval[0] if confidence_interval else None
                ),
                "mean_difference_ci_95_high": (
                    confidence_interval[1] if confidence_interval else None
                ),
            }
        )

lines = [
    f"# {NUMERIC_COLUMN} by {GROUP_COLUMN}",
    "",
    f"Used **{test_name}** to compare `{NUMERIC_COLUMN}` across "
    f"`{GROUP_COLUMN}` groups.",
    "",
    "| Group | Count | Mean radius | Standard deviation |",
    "|---|---:|---:|---:|",
]

for group in group_names:
    summary = group_summaries[group]
    label = {"B": "Benign (B)", "M": "Malignant (M)"}.get(group, group)
    lines.append(
        f"| {label} | {summary['count']} | {summary['mean']:.4f} | "
        f"{summary['standard_deviation']:.4f} |"
    )

lines.extend(
    [
        "",
        (
            f"- Test statistic: **t = {statistic:.4f}**"
            if len(group_names) == 2
            else f"- Test statistic: **F = {statistic:.4f}**"
        ),
        (
            f"- Degrees of freedom (Welch approximation): "
            f"**{degrees_freedom:.2f}**"
            if len(group_names) == 2
            else f"- Degrees of freedom: **{degrees_freedom[0]} and "
            f"{degrees_freedom[1]}**"
        ),
        f"- p-value: **{p_value:.6g}**",
    ]
)

if mean_difference is not None and confidence_interval is not None:
    label_first = {"B": "Benign", "M": "Malignant"}.get(
        group_names[0], group_names[0]
    )
    label_second = {"B": "Benign", "M": "Malignant"}.get(
        group_names[1], group_names[1]
    )
    lines.append(
        f"- Mean difference ({label_first} minus {label_second}): "
        f"**{mean_difference:.4f}** "
        f"(95% confidence interval: {confidence_interval[0]:.4f} to "
        f"{confidence_interval[1]:.4f})"
    )

lines.extend(
    [
        "",
        f"**Conclusion:** {conclusion}",
        "",
        "## What the p-value means",
        "",
        "If the groups truly had the same average radius, and the test's "
        "assumptions held, the p-value is the probability of getting a "
        "difference this large or larger just from random sampling. A very "
        "small p-value is evidence against equal group averages; it is not "
        "the probability that the no-difference explanation is true.",
        "",
        "## What this does and does not tell us",
        "",
        (
            "The test compares two group averages; it does not show that "
            "radius causes a diagnosis, that every individual can be "
            "classified correctly, or that the difference is clinically "
            "important. Welch's test allows unequal group variances but "
            "assumes independent observations and reasonably well-behaved "
            "sampling distributions. If this comparison was selected after "
            "testing many measurements, the chance of finding a small "
            "p-value by chance is higher."
            if len(group_names) == 2
            else
            "ANOVA tests whether there is evidence that at least one group "
            "average differs; by itself, it does not identify which groups "
            "differ. It does not show that a measurement causes group "
            "membership or that a difference is practically important. "
            "Classical one-way ANOVA assumes independent observations, "
            "reasonably well-behaved within-group distributions, and similar "
            "variances. Follow-up comparisons need to account for multiple "
            "testing."
        ),
        (
            "If this comparison was selected after testing many measurements, "
            "the chance of finding a small p-value by chance is higher."
            if len(group_names) > 2
            else ""
        ),
        "",
        "Run `python3 scripts/group_difference_test.py` to regenerate the "
        "report and CSV.",
    ]
)

REPORT_OUTPUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"Wrote {REPORT_OUTPUT}")
print(f"Wrote {CSV_OUTPUT}")
