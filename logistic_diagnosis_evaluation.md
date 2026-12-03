# Logistic regression: predicting diagnosis

The target is `diagnosis`, which has two categories: benign (`B`) and malignant (`M`). Logistic regression is therefore used as a classifier, not as a numeric prediction model.

## Columns used

Predictors: all 30 cell-measurement columns (mean, standard error, and worst values for radius, texture, perimeter, area, smoothness, compactness, concavity, concave points, symmetry, and fractal dimension). The ID column is excluded because it is only an identifier.

## Train/test check

Used a stratified random split: **455 training samples (80%)** to fit the model and **114 test samples (20%)** held back for evaluation. The split used random seed 42. Scaling was learned from training data only, then applied to the held-back test data.

| Test-set measure | Result |
|---|---:|
| Accuracy (correct predictions) | 96.5% |
| Error rate (incorrect predictions) | 3.5% |
| Precision for malignant (of predicted M, fraction truly M) | 97.5% |
| Recall for malignant (of actual M, fraction found) | 92.9% |
| F1 for malignant (combined precision and recall) | 95.1% |
| ROC AUC (ranking separation; 0.5 is chance, 1 is perfect) | 0.996 |

### Test-set prediction counts

| Actual diagnosis | Predicted benign | Predicted malignant |
|---|---:|---:|
| Benign | 71 | 1 |
| Malignant | 3 | 39 |

## Beginner-friendly interpretation and limits

On this particular held-back test set, the model got 96.5% of samples right; its error rate was 3.5%. This is a useful check on data the model did not use for fitting, but it does not promise the same performance on new patients or other hospitals.

R² and a numeric typical error are not appropriate here because the target is a category. The error rate and the malignant precision/recall describe its classification errors instead.

The result is based on one random split of a small, specific dataset. Performance can vary with a different split or population. Many measurement columns are related to one another, and a single split does not fully measure that uncertainty. The model learns patterns in these records; it does not establish causes and should not be treated as a clinical diagnostic tool.

Run `python3 scripts/logistic_diagnosis_model.py` to regenerate the report and metrics CSV.
