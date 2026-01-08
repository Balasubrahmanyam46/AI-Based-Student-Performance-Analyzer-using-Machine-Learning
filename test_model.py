import pandas as pd
import mysql.connector
import pickle
from sklearn.metrics import accuracy_score, classification_report

# Load model
with open("model/student_model.pkl", "rb") as f:
    data = pickle.load(f)
    model = data["model"]
    scaler = data["scaler"]

# Connect to DB
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Balu_161005",
    database="student_db"
)
df = pd.read_sql("SELECT Math, Physics, Chemistry, English, Attendance FROM students", conn)
conn.close()

# Prepare true labels
y_true = []
for avg in df.mean(axis=1):
    if avg >= 85:
        y_true.append("A")
    elif avg >= 70:
        y_true.append("B")
    elif avg >= 55:
        y_true.append("C")
    elif avg >= 40:
        y_true.append("D")
    else:
        y_true.append("F")

# Predict
X_scaled = scaler.transform(df)
y_pred = model.predict(X_scaled)

# Evaluation
print("Model Accuracy:", accuracy_score(y_true, y_pred))
print("\nClassification Report:\n")
print(classification_report(y_true, y_pred))
