import csv
from collections import Counter


DATA_PATH = "/workspaces/my-data-analysis/data.csv"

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

widths = Counter(len(row) for row in rows)
diagnoses = Counter(row[1] for row in rows)
blank_cells = sum(value.strip() == "" for row in rows for value in row)
numeric_cells = [float(value) for row in rows for value in row[2:]]

print(f"Rows: {len(rows)}")
print(f"Columns: {len(rows[0]) if rows else 0}")
print(f"Column counts: {dict(widths)}")
print(f"Blank cells: {blank_cells}")
print(f"Diagnoses: {dict(diagnoses)}")
print(f"Unique IDs: {len({row[0] for row in rows})}")
print(f"Numeric measurement range: {min(numeric_cells)} to {max(numeric_cells)}")

for suffix_index, suffix in enumerate(("mean", "se", "worst")):
    for feature_index, feature in enumerate(FEATURES):
        column_index = 2 + suffix_index * len(FEATURES) + feature_index
        values = [float(row[column_index]) for row in rows]
        print(
            f"{feature}_{suffix}: "
            f"min={min(values):g}, max={max(values):g}"
        )
