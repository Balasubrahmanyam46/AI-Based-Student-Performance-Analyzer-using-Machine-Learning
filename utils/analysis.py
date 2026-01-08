# utils/analysis.py

def pass_fail(scores):
    """
    If any subject is below 35, student fails
    Otherwise, student passes
    """
    for mark in scores.values():
        if mark < 35:
            return "Fail"
    return "Pass"

def grade_to_performance(grade):
    """
    Convert grade to performance description
    """
    mapping = {
        "A": "Excellent",
        "B": "Good",
        "C": "Average",
        "D": "Poor",
        "F": "Fail"
    }
    return mapping.get(grade, "Unknown")

def subject_analysis(scores):
    """
    Returns weak and strong subjects
    Weak: marks < 50
    Strong: marks >= 70
    """
    weak = [sub for sub, mark in scores.items() if mark < 50]
    strong = [sub for sub, mark in scores.items() if mark >= 70]
    return weak, strong

def suggestions(attendance, weak_subjects):
    """
    Generate suggestions based on attendance and weak subjects
    """
    tips = []
    if attendance < 75:
        tips.append("Increase attendance to at least 75%")
    for sub in weak_subjects:
        tips.append(f"Focus more on {sub}")
    if not tips:
        tips.append("Keep up the good work!")
    return tips

def calculate_grade(scores):
    """
    Calculate grade based on average of all subjects
    Returns 'F' if any subject < 35
    """
    if any(mark < 35 for mark in scores.values()):
        return "F"
    avg = sum(scores.values()) / len(scores)
    if avg >= 85:
        return "A"
    elif avg >= 70:
        return "B"
    elif avg >= 50:
        return "C"
    elif avg >= 35:
        return "D"
    else:
        return "F"
