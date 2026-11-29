import csv
import os
import random
from pathlib import Path


RAW_DATA_PATH = Path("data/raw/student_records.csv")

COLUMNS = [
    "student_id",
    "name",
    "semester",
    "course",
    "subject",
    "marks_obtained",
    "max_marks",
    "classes_attended",
    "total_classes",
]


def ensure_directories() -> None:
    for folder in [
        "data/raw",
        "data/processed",
        "data/exports/charts",
        "docs",
        "notebooks",
        "src",
    ]:
        os.makedirs(folder, exist_ok=True)


def add_student_record(record: dict, csv_path: Path = RAW_DATA_PATH) -> None:
    ensure_directories()
    file_exists = csv_path.exists()
    with open(csv_path, mode="a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=COLUMNS)
        if not file_exists:
            writer.writeheader()
        writer.writerow({col: record.get(col, "") for col in COLUMNS})


def generate_sample_dataset(csv_path: Path = RAW_DATA_PATH, seed: int = 42) -> Path:
    ensure_directories()
    random.seed(seed)

    students = [
        ("STU101", "Aarav Sharma", "B.Tech AIML"),
        ("STU102", "Diya Kulkarni", "B.Tech AIML"),
        ("STU103", "Rohan Patil", "B.Tech AIML"),
        ("STU104", "Sneha Deshmukh", "B.Tech AIML"),
        ("STU105", "Kabir Joshi", "B.Tech AIML"),
        ("STU106", "Ananya Verma", "B.Tech AIML"),
        ("STU107", "Siddharth Nair", "B.Tech AIML"),
        ("STU108", "Meera Iyer", "B.Tech AIML"),
        ("STU109", "Vikram Jadhav", "B.Tech AIML"),
        ("STU110", "Priya Shinde", "B.Tech AIML"),
        ("STU111", "Aditya Pawar", "B.Tech AIML"),
        ("STU112", "Neha Kale", "B.Tech AIML"),
        ("STU113", "Omkar Gaikwad", "B.Tech AIML"),
        ("STU114", "Tanvi Gokhale", "B.Tech AIML"),
        ("STU115", "Karan More", "B.Tech AIML"),
    ]

    semester_subjects = {
        1: ["Engineering Mathematics", "Programming in C", "Applied Chemistry", "Communication Skills"],
        2: ["Data Structures", "Python Programming", "Discrete Mathematics", "Digital Logic"],
    }

    rows = []
    for student_id, name, course in students:
        # Base ability tier per student for realistic distributions
        ability = random.randint(45, 92)
        base_attendance = random.randint(24, 40)

        for sem, subjects in semester_subjects.items():
            for subj in subjects:
                marks = max(18, min(100, ability + random.randint(-12, 12)))
                attended = max(15, min(40, base_attendance + random.randint(-4, 3)))
                rows.append(
                    {
                        "student_id": student_id,
                        "name": name,
                        "semester": sem,
                        "course": course,
                        "subject": subj,
                        "marks_obtained": marks,
                        "max_marks": 100,
                        "classes_attended": attended,
                        "total_classes": 40,
                    }
                )

    # Inject realistic anomalies for data cleaning demonstration
    rows[2]["marks_obtained"] = ""          # Missing mark
    rows[7]["classes_attended"] = ""        # Missing attendance
    rows[12]["marks_obtained"] = 108        # Out-of-range mark (> max_marks)
    rows[19]["name"] = "  Kabir Joshi  "    # Extra whitespace
    rows.append(rows[0].copy())             # Duplicate record

    with open(csv_path, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    return csv_path


if __name__ == "__main__":
    path = generate_sample_dataset()
    print(f"Sample dataset generated at: {path}")