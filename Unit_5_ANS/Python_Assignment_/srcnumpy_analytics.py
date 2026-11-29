from pathlib import Path
import numpy as np
import pandas as pd


CLEANED_DATA_PATH = Path("data/processed/cleaned_student_records.csv")


def compute_numpy_statistics(df: pd.DataFrame) -> dict:
    marks = df["marks_obtained"].to_numpy(dtype=float)
    percentages = df["percentage"].to_numpy(dtype=float)
    attended = df["classes_attended"].to_numpy(dtype=float)
    total_classes = df["total_classes"].to_numpy(dtype=float)

    attendance_pct_arr = np.round((attended / total_classes) * 100, 2)

    return {
        "total_records": int(marks.size),
        "mean_marks": round(float(np.mean(marks)), 2),
        "median_marks": round(float(np.median(marks)), 2),
        "max_marks": round(float(np.max(marks)), 2),
        "min_marks": round(float(np.min(marks)), 2),
        "std_marks": round(float(np.std(marks, ddof=1)), 2) if marks.size > 1 else 0.0,
        "mean_percentage": round(float(np.mean(percentages)), 2),
        "mean_attendance_pct": round(float(np.mean(attendance_pct_arr)), 2),
        "median_attendance_pct": round(float(np.median(attendance_pct_arr)), 2),
        "min_attendance_pct": round(float(np.min(attendance_pct_arr)), 2),
        "max_attendance_pct": round(float(np.max(attendance_pct_arr)), 2),
    }


if __name__ == "__main__":
    data = pd.read_csv(CLEANED_DATA_PATH)
    stats = compute_numpy_statistics(data)
    for k, v in stats.items():
        print(f"{k}: {v}")