# utils/predictions.py
import pickle
from utils.analysis import calculate_grade

# Load trained model
with open('model/student_model.pkl', 'rb') as f:
    data = pickle.load(f)
    model = data['model']
    scaler = data['scaler']

def predict_grade(scores):
    """
    Predict grade using ML model for average prediction
    But enforce F if any subject < 35
    scores: list of marks + attendance
    """
    # ML prediction
    scaled = scaler.transform([scores])
    predicted_grade = model.predict(scaled)[0]

    # Enforce failing grade if any subject <35
    subject_scores = scores[:-1]  # exclude attendance
    subject_dict = {f"sub{i}": mark for i, mark in enumerate(subject_scores)}
    final_grade = calculate_grade(subject_dict)

    return final_grade
