from src.data_cleaner import clean_dataset
from src.numpy_analytics import compute_numpy_statistics
from src.pandas_eda import export_eda_outputs
from src.record_system import generate_sample_dataset
from src.visualizer import save_all_charts


def run_pipeline() -> None:
    raw_path = generate_sample_dataset()
    print(f"[1/4] Generated raw dataset: {raw_path}")

    cleaned_df, cleaning_info = clean_dataset()
    print(f"[2/4] Cleaned dataset ({cleaning_info['final_rows']} rows) & wrote cleaning report.")

    stats = compute_numpy_statistics(cleaned_df)
    export_eda_outputs(cleaned_df)
    print(f"[3/4] Completed NumPy stats (Mean={stats['mean_marks']}) & Pandas EDA report.")

    charts = save_all_charts(cleaned_df)
    print(f"[4/4] Generated {len(charts)} Matplotlib/Seaborn charts in data/exports/charts/.")
    print("\nRun dashboard with: streamlit run src/dashboard.py")


if __name__ == "__main__":
    run_pipeline()