import pandas as pd
import mysql.connector
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
import pickle

# Connect to MySQL
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Balu_161005",
    database="student_db"
)
df = pd.read_sql("SELECT Math,Physics,Chemistry,English,Attendance FROM students", conn)
conn.close()

# Labels based on average marks
X = df
y = []
for avg in df.mean(axis=1):
    if avg >= 85:
        y.append("A")
    elif avg >= 70:
        y.append("B")
    elif avg >= 55:
        y.append("C")
    elif avg >= 40:
        y.append("D")
    else:
        y.append("F")

# Scale features and train model
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)
model = RandomForestClassifier()
model.fit(X_scaled, y)

# Save model
with open("model/student_model.pkl", "wb") as f:
    pickle.dump({"model": model, "scaler": scaler}, f)
