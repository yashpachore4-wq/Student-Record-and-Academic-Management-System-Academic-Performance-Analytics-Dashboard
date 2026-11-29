from pathlib import Path
import pandas as pd
import streamlit as st

from data_cleaner import clean_dataset
from numpy_analytics import compute_numpy_statistics
from pandas_eda import run_exploratory_analysis
from record_system import RAW_DATA_PATH, add_student_record, generate_sample_dataset
from visualizer import (
    plot_correlation_heatmap,
    plot_grade_countplot,
    plot_grade_pie,
    plot_marks_histogram,
    plot_semester_line,
    plot_subject_bar,
    plot_subject_boxplot,
)


st.set_page_config(
    page_title="Academic Performance Analytics Dashboard",
    page_icon="🎓",
    layout="wide",
)


def load_data() -> pd.DataFrame:
    if not Path(RAW_DATA_PATH).exists():
        generate_sample_dataset()
    cleaned_df, _ = clean_dataset()
    return cleaned_df


def main() -> None:
    st.title("🎓 Student Record & Academic Performance Analytics Dashboard")
    st.caption("Interactive institutional analytics powered by Python, NumPy, Pandas, Matplotlib, and Seaborn")

    df = load_data()

    # Sidebar: Filters & Record Entry
    st.sidebar.header("Filter Academic Records")
    semesters = sorted(df["semester"].unique().tolist())
    selected_sems = st.sidebar.multiselect("Semester", semesters, default=semesters)

    subjects = sorted(df["subject"].unique().tolist())
    selected_subjects = st.sidebar.multiselect("Subject", subjects, default=subjects)

    min_attendance = st.sidebar.slider("Minimum Attendance (%)", 0, 100, 0)

    filtered_df = df[
        (df["semester"].isin(selected_sems))
        & (df["subject"].isin(selected_subjects))
        & (df["attendance_pct"] >= min_attendance)
    ]

    with st.sidebar.expander("➕ Add Student Record"):
        with st.form("add_record_form", clear_on_submit=True):
            s_id = st.text_input("Student ID", placeholder="STU116")
            s_name = st.text_input("Student Name", placeholder="Ritesh Dakle")
            s_sem = st.selectbox("Semester", [1, 2, 3, 4])
            s_course = st.text_input("Course", value="B.Tech AIML")
            s_subj = st.text_input("Subject", placeholder="Python Programming")
            s_marks = st.number_input("Marks Obtained", min_value=0, max_value=100, value=85)
            s_att = st.number_input("Classes Attended (out of 40)", min_value=0, max_value=40, value=36)
            submitted = st.form_submit_button("Save Record")

            if submitted and s_id and s_name and s_subj:
                add_student_record(
                    {
                        "student_id": s_id,
                        "name": s_name,
                        "semester": s_sem,
                        "course": s_course,
                        "subject": s_subj,
                        "marks_obtained": s_marks,
                        "max_marks": 100,
                        "classes_attended": s_att,
                        "total_classes": 40,
                    }
                )
                st.success("Record saved! Refreshing dashboard...")
                st.rerun()

    if filtered_df.empty:
        st.warning("No records match the current filter selection. Adjust the filters in the sidebar.")
        return

    # NumPy & Pandas Computations
    np_stats = compute_numpy_statistics(filtered_df)
    eda = run_exploratory_analysis(filtered_df)
    topper = eda["top_students"].iloc[0]

    # Top KPI Metrics Row
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Total Students", filtered_df["student_id"].nunique())
    col2.metric("Average Marks", f"{np_stats['mean_marks']} / 100")
    col3.metric("Median / Std Dev", f"{np_stats['median_marks']} / ±{np_stats['std_marks']}")
    col4.metric("Highest Scorer", f"{topper['name']} ({topper['avg_percentage']}%)")
    col5.metric("Avg Attendance", f"{np_stats['mean_attendance_pct']}%")

    st.divider()

    # Dashboard Tabs
    tab1, tab2, tab3, tab4 = st.tabs(
        ["📊 Performance & Trends", "📈 Distributions & Correlation", "🎯 Academic Insights", "📋 Student Records"]
    )

    with tab1:
        c1, c2 = st.columns(2)
        with c1:
            st.pyplot(plot_subject_bar(filtered_df))
        with c2:
            st.pyplot(plot_semester_line(filtered_df))

        c3, c4 = st.columns(2)
        with c3:
            st.pyplot(plot_grade_pie(filtered_df))
        with c4:
            st.pyplot(plot_grade_countplot(filtered_df))

    with tab2:
        c1, c2 = st.columns(2)
        with c1:
            st.pyplot(plot_marks_histogram(filtered_df))
        with c2:
            st.pyplot(plot_subject_boxplot(filtered_df))

        st.pyplot(plot_correlation_heatmap(filtered_df))

    with tab3:
        best_subject = eda["subject_summary"].iloc[0]
        st.info(
            f"**Key Insight:** **{best_subject['subject']}** leads with an average of "
            f"**{best_subject['avg_marks']}**, while **{len(eda['support_students'])}** student(s) "
            f"fall below the 60% marks or 75% attendance threshold."
        )

        col_left, col_right = st.columns(2)
        with col_left:
            st.subheader("🏆 Top Performing Students")
            st.dataframe(eda["top_students"], use_container_width=True, hide_index=True)

        with col_right:
            st.subheader("⚠️ Students Requiring Support")
            if eda["support_students"].empty:
                st.success("All students meet attendance and academic benchmarks.")
            else:
                st.dataframe(eda["support_students"], use_container_width=True, hide_index=True)

        st.subheader("📚 Subject-Wise Statistical Summary")
        st.dataframe(eda["subject_summary"], use_container_width=True, hide_index=True)

    with tab4:
        st.subheader("Cleaned Academic Dataset")
        st.dataframe(filtered_df, use_container_width=True, hide_index=True)

        csv_bytes = filtered_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="⬇️ Download Filtered Dataset (CSV)",
            data=csv_bytes,
            file_name="filtered_academic_records.csv",
            mime="text/csv",
        )


if __name__ == "__main__":
    main()