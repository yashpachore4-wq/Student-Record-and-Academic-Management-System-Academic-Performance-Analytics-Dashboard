from pathlib import Path
import numpy as np
import pandas as pd


RAW_DATA_PATH = Path("data/raw/student_records.csv")
CLEANED_DATA_PATH = Path("data/processed/cleaned_student_records.csv")
CLEANING_REPORT_PATH = Path("docs/data_cleaning_report.md")


def assign_grades(percentages: pd.Series) -> np.ndarray:
    conditions = [
        percentages >= 90,
        percentages >= 80,
        percentages >= 70,
        percentages >= 60,
        percentages >= 50,
    ]
    choices = ["A+", "A", "B", "C", "D"]
    return np.select(conditions, choices, default="F")


def clean_dataset(
    raw_path: Path = RAW_DATA_PATH,
    cleaned_path: Path = CLEANED_DATA_PATH,
    report_path: Path = CLEANING_REPORT_PATH,
) -> tuple[pd.DataFrame, dict]:
    df_raw = pd.read_csv(raw_path)
    initial_rows = len(df_raw)
    missing_before = df_raw.isna().sum().to_dict()

    df = df_raw.copy()

    # 1. Strip whitespace in string columns
    for col in ["student_id", "name", "course", "subject"]:
        df[col] = df[col].astype(str).str.strip()

    # 2. Drop rows missing essential identifiers
    df = df.replace({"": np.nan, "nan": np.nan, "None": np.nan})
    df = df.dropna(subset=["student_id", "name", "semester", "subject"])

    # 3. Remove duplicate student-semester-subject records
    duplicates_removed = int(df.duplicated(subset=["student_id", "semester", "subject"]).sum())
    df = df.drop_duplicates(subset=["student_id", "semester", "subject"], keep="first")

    # 4. Convert numeric fields safely
    numeric_cols = ["semester", "marks_obtained", "max_marks", "classes_attended", "total_classes"]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["semester"] = df["semester"].astype(int)
    df["max_marks"] = df["max_marks"].fillna(100)
    df["total_classes"] = df["total_classes"].fillna(40)

    # 5. Impute missing marks and attendance using subject median
    df["marks_obtained"] = df["marks_obtained"].fillna(
        df.groupby("subject")["marks_obtained"].transform("median")
    )
    df["classes_attended"] = df["classes_attended"].fillna(
        df.groupby("subject")["classes_attended"].transform("median")
    )

    # 6. Clamp out-of-range values
    invalid_marks = int(((df["marks_obtained"] < 0) | (df["marks_obtained"] > df["max_marks"])).sum())
    df["marks_obtained"] = df["marks_obtained"].clip(lower=0, upper=df["max_marks"])
    df["classes_attended"] = df["classes_attended"].clip(lower=0, upper=df["total_classes"])

    # 7. Derived metrics: percentage, attendance_pct, grade, support_status
    df["percentage"] = np.round((df["marks_obtained"] / df["max_marks"]) * 100, 2)
    df["attendance_pct"] = np.round((df["classes_attended"] / df["total_classes"]) * 100, 2)
    df["grade"] = assign_grades(df["percentage"])
    df["status"] = np.where(
        (df["percentage"] < 60) | (df["attendance_pct"] < 75),
        "Needs Support",
        "Satisfactory",
    )

    cleaned_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(cleaned_path, index=False)

    summary = {
        "initial_rows": initial_rows,
        "final_rows": len(df),
        "duplicates_removed": duplicates_removed,
        "invalid_marks_clamped": invalid_marks,
        "missing_before": missing_before,
        "missing_after": df.isna().sum().to_dict(),
    }

    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_text = f"""# Data Cleaning Report

- **Source File:** `{raw_path}`
- **Cleaned Output:** `{cleaned_path}`
- **Initial Record Count:** {summary['initial_rows']}
- **Final Cleaned Record Count:** {summary['final_rows']}
- **Duplicate Records Removed:** {summary['duplicates_removed']}
- **Out-of-Range Marks Clamped:** {summary['invalid_marks_clamped']}

## Missing Values Before Cleaning
{pd.Series(missing_before).to_markdown()}

## Missing Values After Cleaning
{pd.Series(summary['missing_after']).to_markdown()}
"""
    report_path.write_text(report_text, encoding="utf-8")
    return df, summary


if __name__ == "__main__":
    cleaned_df, info = clean_dataset()
    print("Cleaning complete:", info)