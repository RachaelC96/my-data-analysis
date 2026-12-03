import csv
from pathlib import Path

from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


WORKSPACE = Path(__file__).resolve().parents[1]
DATA_PATH = WORKSPACE / "data.csv"
REPORT_PATH = WORKSPACE / "logistic_diagnosis_evaluation.md"
CSV_PATH = WORKSPACE / "logistic_diagnosis_evaluation.csv"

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

X = [[float(value) for value in row[2:]] for row in rows]
y = [row[1].strip() for row in rows]
if set(y) != {"B", "M"}:
    raise ValueError(f"Expected diagnosis labels B and M, found {sorted(set(y))}.")

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y,
)

model = make_pipeline(
    StandardScaler(),
    LogisticRegression(max_iter=5000, random_state=42),
)
model.fit(X_train, y_train)

predictions = model.predict(X_test)
malignant_index = list(model.classes_).index("M")
malignant_probabilities = model.predict_proba(X_test)[:, malignant_index]
accuracy = accuracy_score(y_test, predictions)
error_rate = 1 - accuracy
precision = precision_score(y_test, predictions, pos_label="M", zero_division=0)
recall = recall_score(y_test, predictions, pos_label="M", zero_division=0)
f1 = f1_score(y_test, predictions, pos_label="M", zero_division=0)
roc_auc = roc_auc_score(
    [1 if label == "M" else 0 for label in y_test],
    malignant_probabilities,
)
matrix = confusion_matrix(y_test, predictions, labels=["B", "M"])
true_benign, false_malignant, false_benign, true_malignant = (
    int(value) for value in matrix.ravel()
)

with CSV_PATH.open("w", newline="", encoding="utf-8") as output_file:
    writer = csv.DictWriter(
        output_file,
        fieldnames=[
            "target",
            "model",
            "train_rows",
            "test_rows",
            "random_state",
            "accuracy",
            "error_rate",
            "precision_malignant",
            "recall_malignant",
            "f1_malignant",
            "roc_auc",
            "true_benign",
            "false_malignant",
            "false_benign",
            "true_malignant",
        ],
    )
    writer.writeheader()
    writer.writerow(
        {
            "target": "diagnosis",
            "model": "scaled logistic regression",
            "train_rows": len(X_train),
            "test_rows": len(X_test),
            "random_state": 42,
            "accuracy": accuracy,
            "error_rate": error_rate,
            "precision_malignant": precision,
            "recall_malignant": recall,
            "f1_malignant": f1,
            "roc_auc": roc_auc,
            "true_benign": true_benign,
            "false_malignant": false_malignant,
            "false_benign": false_benign,
            "true_malignant": true_malignant,
        }
    )

report = [
    "# Logistic regression: predicting diagnosis",
    "",
    "The target is `diagnosis`, which has two categories: benign (`B`) and "
    "malignant (`M`). Logistic regression is therefore used as a classifier, "
    "not as a numeric prediction model.",
    "",
    "## Columns used",
    "",
    "Predictors: all 30 cell-measurement columns (mean, standard error, and "
    "worst values for radius, texture, perimeter, area, smoothness, "
    "compactness, concavity, concave points, symmetry, and fractal dimension). "
    "The ID column is excluded because it is only an identifier.",
    "",
    "## Train/test check",
    "",
    f"Used a stratified random split: **{len(X_train)} training samples "
    f"({len(X_train) / len(rows):.0%})** to fit the model and **{len(X_test)} "
    f"test samples ({len(X_test) / len(rows):.0%})** held back for evaluation. "
    "The split used random seed 42. Scaling was learned from training data "
    "only, then applied to the held-back test data.",
    "",
    "| Test-set measure | Result |",
    "|---|---:|",
    f"| Accuracy (correct predictions) | {accuracy:.1%} |",
    f"| Error rate (incorrect predictions) | {error_rate:.1%} |",
    f"| Precision for malignant (of predicted M, fraction truly M) | {precision:.1%} |",
    f"| Recall for malignant (of actual M, fraction found) | {recall:.1%} |",
    f"| F1 for malignant (combined precision and recall) | {f1:.1%} |",
    f"| ROC AUC (ranking separation; 0.5 is chance, 1 is perfect) | {roc_auc:.3f} |",
    "",
    "### Test-set prediction counts",
    "",
    "| Actual diagnosis | Predicted benign | Predicted malignant |",
    "|---|---:|---:|",
    f"| Benign | {true_benign} | {false_malignant} |",
    f"| Malignant | {false_benign} | {true_malignant} |",
    "",
    "## Beginner-friendly interpretation and limits",
    "",
    f"On this particular held-back test set, the model got {accuracy:.1%} of "
    f"samples right; its error rate was {error_rate:.1%}. This is a useful "
    "check on data the model did not use for fitting, but it does not promise "
    "the same performance on new patients or other hospitals.",
    "",
    "R² and a numeric typical error are not appropriate here because the "
    "target is a category. The error rate and the malignant precision/recall "
    "describe its classification errors instead.",
    "",
    "The result is based on one random split of a small, specific dataset. "
    "Performance can vary with a different split or population. Many "
    "measurement columns are related to one another, and a single split does "
    "not fully measure that uncertainty. The model learns patterns in these "
    "records; it does not establish causes and should not be treated as a "
    "clinical diagnostic tool.",
    "",
    "Run `python3 scripts/logistic_diagnosis_model.py` to regenerate the "
    "report and metrics CSV.",
]
REPORT_PATH.write_text("\n".join(report) + "\n", encoding="utf-8")

print(f"Wrote {REPORT_PATH}")
print(f"Wrote {CSV_PATH}")
