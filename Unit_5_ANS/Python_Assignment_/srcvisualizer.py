from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


CLEANED_DATA_PATH = Path("data/processed/cleaned_student_records.csv")
CHARTS_DIR = Path("data/exports/charts")

sns.set_theme(style="whitegrid", palette="viridis")


def plot_subject_bar(df: pd.DataFrame) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(8, 4.5))
    subj_avg = df.groupby("subject", as_index=False)["percentage"].mean().sort_values("percentage", ascending=False)
    sns.barplot(data=subj_avg, x="subject", y="percentage", ax=ax)
    ax.set_title("Subject-Wise Average Percentage")
    ax.set_xlabel("Subject")
    ax.set_ylabel("Average Percentage (%)")
    ax.set_ylim(0, 100)
    plt.xticks(rotation=25, ha="right")
    fig.tight_layout()
    return fig


def plot_grade_pie(df: pd.DataFrame) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(6.5, 5))
    grade_counts = df["grade"].value_counts()
    ax.pie(
        grade_counts.values,
        labels=grade_counts.index,
        autopct="%1.1f%%",
        startangle=140,
        colors=sns.color_palette("Set2", len(grade_counts)),
    )
    ax.set_title("Grade Distribution Share")
    fig.tight_layout()
    return fig


def plot_semester_line(df: pd.DataFrame) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    sem_trend = (
        df.groupby("semester", as_index=False)[["percentage", "attendance_pct"]]
        .mean()
        .sort_values("semester")
    )
    ax.plot(sem_trend["semester"], sem_trend["percentage"], marker="o", linewidth=2.5, label="Avg Percentage (%)")
    ax.plot(sem_trend["semester"], sem_trend["attendance_pct"], marker="s", linewidth=2.5, label="Avg Attendance (%)")
    ax.set_xticks(sem_trend["semester"])
    ax.set_ylim(0, 100)
    ax.set_title("Semester-Wise Performance & Attendance Trend")
    ax.set_xlabel("Semester")
    ax.set_ylabel("Percentage (%)")
    ax.legend()
    fig.tight_layout()
    return fig


def plot_marks_histogram(df: pd.DataFrame) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    sns.histplot(data=df, x="marks_obtained", bins=10, kde=True, ax=ax, color="#2b8cbe")
    ax.set_title("Distribution of Student Marks")
    ax.set_xlabel("Marks Obtained")
    ax.set_ylabel("Frequency")
    fig.tight_layout()
    return fig


def plot_subject_boxplot(df: pd.DataFrame) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    sns.boxplot(data=df, x="subject", y="marks_obtained", ax=ax)
    ax.set_title("Subject-Wise Marks Spread (Box Plot)")
    ax.set_xlabel("Subject")
    ax.set_ylabel("Marks Obtained")
    plt.xticks(rotation=25, ha="right")
    fig.tight_layout()
    return fig


def plot_correlation_heatmap(df: pd.DataFrame) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(6.5, 5))
    numeric_df = df[["semester", "marks_obtained", "classes_attended", "percentage", "attendance_pct"]]
    corr = numeric_df.corr()
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", vmin=-1, vmax=1, ax=ax)
    ax.set_title("Academic Metrics Correlation Heatmap")
    fig.tight_layout()
    return fig


def plot_grade_countplot(df: pd.DataFrame) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    order = ["A+", "A", "B", "C", "D", "F"]
    sns.countplot(data=df, x="grade", order=order, ax=ax, palette="viridis", hue="grade", legend=False)
    ax.set_title("Student Grade Count Plot")
    ax.set_xlabel("Grade")
    ax.set_ylabel("Number of Records")
    fig.tight_layout()
    return fig


def save_all_charts(df: pd.DataFrame, output_dir: Path = CHARTS_DIR) -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    charts = {
        "01_subject_bar.png": plot_subject_bar(df),
        "02_grade_pie.png": plot_grade_pie(df),
        "03_semester_line.png": plot_semester_line(df),
        "04_marks_histogram.png": plot_marks_histogram(df),
        "05_subject_boxplot.png": plot_subject_boxplot(df),
        "06_correlation_heatmap.png": plot_correlation_heatmap(df),
        "07_grade_countplot.png": plot_grade_countplot(df),
    }
    saved_paths = []
    for filename, fig in charts.items():
        path = output_dir / filename
        fig.savefig(path, dpi=150)
        plt.close(fig)
        saved_paths.append(path)
    return saved_paths


if __name__ == "__main__":
    cleaned_df = pd.read_csv(CLEANED_DATA_PATH)
    files = save_all_charts(cleaned_df)
    print(f"Saved {len(files)} charts to {CHARTS_DIR}")