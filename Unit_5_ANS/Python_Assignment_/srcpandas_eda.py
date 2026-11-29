from pathlib import Path
import pandas as pd


CLEANED_DATA_PATH = Path("data/processed/cleaned_student_records.csv")
SUMMARY_EXPORT_PATH = Path("data/exports/summary_report.csv")
EDA_REPORT_PATH = Path("docs/eda_and_visualization_report.md")


def run_exploratory_analysis(df: pd.DataFrame) -> dict:
    # Student-level aggregation
    student_summary = (
        df.groupby(["student_id", "name"], as_index=False)
        .agg(
            subjects_taken=("subject", "count"),
            total_marks=("marks_obtained", "sum"),
            avg_percentage=("percentage", "mean"),
            avg_attendance=("attendance_pct", "mean"),
        )
        .round(2)
        .sort_values(by="avg_percentage", ascending=False)
    )

    # Toppers (Top 5)
    top_students = student_summary.head(5).copy()

    # Students requiring academic or attendance support
    support_students = student_summary[
        (student_summary["avg_percentage"] < 60) | (student_summary["avg_attendance"] < 75)
    ].copy()

    # Subject-wise performance
    subject_summary = (
        df.groupby("subject", as_index=False)
        .agg(
            avg_marks=("marks_obtained", "mean"),
            median_marks=("marks_obtained", "median"),
            max_marks=("marks_obtained", "max"),
            min_marks=("marks_obtained", "min"),
            std_marks=("marks_obtained", "std"),
            avg_attendance=("attendance_pct", "mean"),
        )
        .round(2)
        .sort_values(by="avg_marks", ascending=False)
    )

    # Grade distribution
    grade_order = ["A+", "A", "B", "C", "D", "F"]
    grade_dist = (
        df["grade"]
        .value_counts()
        .reindex(grade_order, fill_value=0)
        .reset_index()
    )
    grade_dist.columns = ["grade", "count"]
    grade_dist["percentage_share"] = ((grade_dist["count"] / len(df)) * 100).round(2)

    # Semester-wise trend
    semester_summary = (
        df.groupby("semester", as_index=False)
        .agg(
            avg_percentage=("percentage", "mean"),
            avg_attendance=("attendance_pct", "mean"),
            student_count=("student_id", "nunique"),
        )
        .round(2)
        .sort_values(by="semester")
    )

    return {
        "student_summary": student_summary,
        "top_students": top_students,
        "support_students": support_students,
        "subject_summary": subject_summary,
        "grade_dist": grade_dist,
        "semester_summary": semester_summary,
    }


def export_eda_outputs(
    df: pd.DataFrame,
    summary_csv: Path = SUMMARY_EXPORT_PATH,
    report_md: Path = EDA_REPORT_PATH,
) -> dict:
    results = run_exploratory_analysis(df)
    summary_csv.parent.mkdir(parents=True, exist_ok=True)
    results["student_summary"].to_csv(summary_csv, index=False)

    best_subject = results["subject_summary"].iloc[0]
    best_semester = results["semester_summary"].sort_values("avg_percentage", ascending=False).iloc[0]
    topper = results["top_students"].iloc[0]

    report_md.parent.mkdir(parents=True, exist_ok=True)
    content = f"""# Exploratory Data Analysis & Insights Report

## Key Highlights
- **Total Students:** {df['student_id'].nunique()}
- **Overall Class Average:** {df['percentage'].mean():.2f}%
- **Overall Average Attendance:** {df['attendance_pct'].mean():.2f}%
- **Highest Scoring Student:** {topper['name']} ({topper['student_id']}) — {topper['avg_percentage']}%
- **Highest Scoring Subject:** {best_subject['subject']} (Avg: {best_subject['avg_marks']})
- **Best Performing Semester:** Semester {int(best_semester['semester'])} (Avg: {best_semester['avg_percentage']}%)
- **Students Requiring Support:** {len(results['support_students'])}

## Top 5 Performing Students
{results['top_students'].to_markdown(index=False)}

## Students Requiring Support (<60% Marks or <75% Attendance)
{results['support_students'].to_markdown(index=False) if not results['support_students'].empty else "None"}

## Subject-Wise Performance
{results['subject_summary'].to_markdown(index=False)}

## Grade Distribution
{results['grade_dist'].to_markdown(index=False)}

## Semester Performance Trend
{results['semester_summary'].to_markdown(index=False)}
"""
    report_md.write_text(content, encoding="utf-8")
    return results


if __name__ == "__main__":
    cleaned_df = pd.read_csv(CLEANED_DATA_PATH)
    export_eda_outputs(cleaned_df)
    print(f"EDA summary exported to {SUMMARY_EXPORT_PATH} and {EDA_REPORT_PATH}")