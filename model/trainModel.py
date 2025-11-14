# ============================================================
#  📘 TELCO CUSTOMER CHURN PREDICTION PROJECT
#  Models: Logistic Regression + Decision Tree
#  Dashboard-ready backend (Flask)
# ============================================================

# --- 1️⃣ Import Libraries ---
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier, plot_tree
from sklearn.metrics import (
    accuracy_score, f1_score, confusion_matrix, classification_report,
    roc_curve, auc
)
import pickle

# --- 2️⃣ Load Dataset ---
df = pd.read_csv("data.csv")

# --- 3️⃣ Data Preprocessing ---

# Drop unnecessary ID column
df.drop('customerID', axis=1, inplace=True)

# Convert TotalCharges to numeric and handle missing values
df['TotalCharges'] = pd.to_numeric(df['TotalCharges'], errors='coerce')
df['TotalCharges'].fillna(df['TotalCharges'].mean(), inplace=True)

# Convert target column
df['Churn'] = df['Churn'].map({'Yes': 1, 'No': 0})

# Encode categorical features
cat_cols = df.select_dtypes(include=['object']).columns
encoder = LabelEncoder()
for col in cat_cols:
    df[col] = encoder.fit_transform(df[col])

# Split into features (X) and target (y)
X = df.drop('Churn', axis=1)
y = df['Churn']

# Split into train/test sets (80/20)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Scale numerical features (important for Logistic Regression)
scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_test = scaler.transform(X_test)

# --- 4️⃣ Model Building ---

# Logistic Regression
log_model = LogisticRegression(max_iter=1000)
log_model.fit(X_train, y_train)

# Decision Tree
tree_model = DecisionTreeClassifier(max_depth=5, random_state=42)
tree_model.fit(X_train, y_train)

# --- 5️⃣ Model Evaluation ---

# Predictions
y_pred_log = log_model.predict(X_test)
y_pred_tree = tree_model.predict(X_test)

# Accuracy & F1 Score
print("🔹 Logistic Regression Accuracy:", accuracy_score(y_test, y_pred_log))
print("🔹 Decision Tree Accuracy:", accuracy_score(y_test, y_pred_tree))
print("🔹 Logistic Regression F1 Score:", f1_score(y_test, y_pred_log))
print("🔹 Decision Tree F1 Score:", f1_score(y_test, y_pred_tree))

# Confusion Matrix
fig, ax = plt.subplots(1, 2, figsize=(10,4))
sns.heatmap(confusion_matrix(y_test, y_pred_log), annot=True, fmt='d', cmap='Blues', ax=ax[0])
ax[0].set_title("Logistic Regression Confusion Matrix")
sns.heatmap(confusion_matrix(y_test, y_pred_tree), annot=True, fmt='d', cmap='Greens', ax=ax[1])
ax[1].set_title("Decision Tree Confusion Matrix")
plt.show()

# --- 6️⃣ ROC Curve Comparison ---
fpr_log, tpr_log, _ = roc_curve(y_test, log_model.predict_proba(X_test)[:,1])
fpr_tree, tpr_tree, _ = roc_curve(y_test, tree_model.predict_proba(X_test)[:,1])
roc_auc_log = auc(fpr_log, tpr_log)
roc_auc_tree = auc(fpr_tree, tpr_tree)

plt.figure(figsize=(7,6))
plt.plot(fpr_log, tpr_log, label=f'Logistic Regression (AUC = {roc_auc_log:.2f})')
plt.plot(fpr_tree, tpr_tree, label=f'Decision Tree (AUC = {roc_auc_tree:.2f})')
plt.plot([0,1], [0,1], 'k--')
plt.xlabel('False Positive Rate')
plt.ylabel('True Positive Rate')
plt.title('ROC Curve Comparison')
plt.legend()
plt.show()

# --- 7️⃣ Visualize Decision Tree ---
plt.figure(figsize=(20,10))
plot_tree(tree_model, filled=True, feature_names=X.columns, class_names=['Stay','Churn'], fontsize=8)
plt.show()

# --- 8️⃣ Top 5 Important Features ---
feature_importance = pd.Series(tree_model.feature_importances_, index=X.columns).sort_values(ascending=False)
print("🔝 Top 5 Important Features for Churn Prediction:")
print(feature_importance.head(5))

# --- 9️⃣ Save Model for Deployment ---
pickle.dump(tree_model, open('churn_model.pkl', 'wb'))
pickle.dump(scaler, open('scaler.pkl', 'wb'))

print("\n✅ Models trained and saved successfully!")