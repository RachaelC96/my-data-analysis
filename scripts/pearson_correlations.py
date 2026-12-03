import csv
import itertools
import statistics
from pathlib import Path


WORKSPACE = Path(__file__).resolve().parents[1]
DATA_PATH = WORKSPACE / "data.csv"
CSV_OUTPUT = WORKSPACE / "pearson_correlations.csv"
REPORT_OUTPUT = WORKSPACE / "strongest_pearson_correlations.md"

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
NUMERIC_COLUMNS = [
    f"{feature}_{suffix}"
    for suffix in ("mean", "se", "worst")
    for feature in FEATURES
]

with DATA_PATH.open(newline="", encoding="utf-8") as data_file:
    rows = list(csv.reader(data_file))

if not rows or any(len(row) != 32 for row in rows):
    raise ValueError("Expected data.csv to contain 32 fields in every row.")

values_by_column = {
    name: [float(row[index + 2]) for row in rows]
    for index, name in enumerate(NUMERIC_COLUMNS)
}

pairs = []
for column_a, column_b in itertools.combinations(NUMERIC_COLUMNS, 2):
    correlation = statistics.correlation(
        values_by_column[column_a],
        values_by_column[column_b],
    )
    pairs.append(
        {
            "column_1": column_a,
            "column_2": column_b,
            "pearson_r": correlation,
            "absolute_r": abs(correlation),
        }
    )

pairs.sort(key=lambda pair: pair["absolute_r"], reverse=True)

with CSV_OUTPUT.open("w", newline="", encoding="utf-8") as output_file:
    writer = csv.DictWriter(
        output_file,
        fieldnames=["column_1", "column_2", "pearson_r", "absolute_r"],
    )
    writer.writeheader()
    writer.writerows(pairs)

top_pairs = pairs[:10]
lines = [
    "# Strongest Pearson correlations",
    "",
    f"Calculated from {len(rows)} samples and all 30 measurement columns. "
    "The ID is excluded because it is an arbitrary identifier, and diagnosis "
    "is excluded because it is categorical.",
    "",
    "Pairs are ranked by absolute Pearson correlation, so both strong "
    "positive and negative relationships can appear.",
    "",
    "| Rank | Column 1 | Column 2 | Pearson r | Direction |",
    "|---:|---|---|---:|---|",
]

for rank, pair in enumerate(top_pairs, start=1):
    direction = "positive (move together)" if pair["pearson_r"] > 0 else "negative (move oppositely)"
    lines.append(
        f"| {rank} | {pair['column_1']} | {pair['column_2']} | "
        f"{pair['pearson_r']:.4f} | {direction} |"
    )

lines.extend(
    [
        "",
        "## Correlation is not cause and effect",
        "",
        "Pearson correlation describes how two measurements vary together; it "
        "does not show that one measurement causes the other. Both may be "
        "associated with another factor, the relationship may be coincidental "
        "or specific to this dataset, or the direction of influence may be "
        "unclear. These are sample-level associations, not proof of cause.",
        "",
        "The full ranking of all 435 measurement-column pairs is in "
        "`pearson_correlations.csv`.",
        "",
        "Run `python3 scripts/pearson_correlations.py` from the workspace to "
        "regenerate these outputs.",
    ]
)
REPORT_OUTPUT.write_text("\n".join(lines) + "\n", encoding="utf-8")

print(f"Wrote {REPORT_OUTPUT}")
print(f"Wrote {CSV_OUTPUT}")
