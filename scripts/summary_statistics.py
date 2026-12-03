import csv
import statistics
from pathlib import Path


WORKSPACE = Path(__file__).resolve().parents[1]
DATA_PATH = WORKSPACE / "data.csv"
CSV_OUTPUT = WORKSPACE / "summary_statistics.csv"
REPORT_OUTPUT = WORKSPACE / "summary_statistics.md"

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
NUMERIC_COLUMNS = [("id", 0)] + [
    (f"{feature}_{suffix}", 2 + suffix_index * len(FEATURES) + feature_index)
    for suffix_index, suffix in enumerate(("mean", "se", "worst"))
    for feature_index, feature in enumerate(FEATURES)
]

with DATA_PATH.open(newline="", encoding="utf-8") as data_file:
    rows = list(csv.reader(data_file))

if not rows or any(len(row) != 32 for row in rows):
    raise ValueError("Expected data.csv to contain 32 fields in every row.")

summaries = []
for column_name, column_index in NUMERIC_COLUMNS:
    values = [float(row[column_index]) for row in rows]
    q1, _, q3 = statistics.quantiles(values, n=4, method="inclusive")
    summaries.append(
        {
            "column": column_name,
            "count": len(values),
            "mean": statistics.mean(values),
            "median": statistics.median(values),
            "standard_deviation": statistics.stdev(values),
            "q1": q1,
            "q3": q3,
        }
    )

with CSV_OUTPUT.open("w", newline="", encoding="utf-8") as output_file:
    writer = csv.DictWriter(output_file, fieldnames=summaries[0].keys())
    writer.writeheader()
    writer.writerows(summaries)

def display_number(value):
    return f"{value:.4g}"


lines = [
    "# Summary statistics for numeric columns",
    "",
    "Statistics are calculated across all 569 samples. Quartiles use linear "
    "interpolation; standard deviation is the sample standard deviation.",
    "",
    "> `id` is included because it is stored as a number, but it is only a "
    "label for each sample. Its mean, spread, and quartiles do not describe "
    "a biological measurement.",
    "",
    "| Numeric column | Count | Mean | Median | Standard deviation | Q1 (25%) | Q3 (75%) |",
    "|---|---:|---:|---:|---:|---:|---:|",
]

for item in summaries:
    lines.append(
        "| {column} | {count} | {mean} | {median} | {std} | {q1} | {q3} |".format(
            column=item["column"],
            count=item["count"],
            mean=display_number(item["mean"]),
            median=display_number(item["median"]),
            std=display_number(item["standard_deviation"]),
            q1=display_number(item["q1"]),
            q3=display_number(item["q3"]),
        )
    )

lines.extend(
    [
        "",
        "### What the statistics mean",
        "",
        "- **Count:** How many samples had a recorded number for that column.",
        "- **Mean:** The arithmetic average; unusually large or small values can pull it away from the typical value.",
        "- **Median:** The halfway point: half the samples are at or below it, and half are at or above it.",
        "- **Standard deviation:** A typical scale of how far values vary around the mean; larger values indicate more spread.",
        "- **Q1 (25%):** About one-quarter of samples have values at or below this point.",
        "- **Q3 (75%):** About three-quarters of samples have values at or below this point; the middle half lies between Q1 and Q3.",
        "",
        "Run `python3 scripts/summary_statistics.py` from the workspace to "
        "regenerate this report and `summary_statistics.csv`.",
    ]
)

REPORT_OUTPUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"Wrote {REPORT_OUTPUT}")
print(f"Wrote {CSV_OUTPUT}")
