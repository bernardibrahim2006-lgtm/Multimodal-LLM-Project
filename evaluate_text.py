import pandas as pd
from sklearn.metrics import classification_report, confusion_matrix

# Load evaluation dataset
file_path = "data/processed/manual_evaluation.csv"
df = pd.read_csv(file_path)

# Actual and predicted labels
y_true = df["human_sentiment"]
y_pred = df["sentiment"]

# Accuracy
accuracy = (y_true == y_pred).mean()

print("\n===== TEXT EVALUATION =====")
print("Total examples:", len(df))
print(f"Accuracy: {accuracy * 100:.2f}%")

# Classification report
print("\n===== PRECISION, RECALL AND F1-SCORE =====")

print(classification_report(
    y_true,
    y_pred,
    labels=["Positive", "Negative", "Neutral"],
    zero_division=0
))

# Confusion matrix
print("\n===== CONFUSION MATRIX =====")

matrix = confusion_matrix(
    y_true,
    y_pred,
    labels=["Positive", "Negative", "Neutral"]
)

matrix_df = pd.DataFrame(
    matrix,
    index=["Actual Positive", "Actual Negative", "Actual Neutral"],
    columns=["Predicted Positive", "Predicted Negative", "Predicted Neutral"]
)

print(matrix_df)
