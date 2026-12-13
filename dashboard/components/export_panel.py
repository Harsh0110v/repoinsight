import streamlit as st

from dashboard.session_state import has_completed_analysis
from src.csv_sanitizer import CSVSanitizer


def dataframe_to_csv(dataframe):

    return CSVSanitizer.to_csv(dataframe)


def render():

    if not has_completed_analysis():
        return

    st.divider()
    st.subheader("Export Analysis Results")

    st.caption(
        "Download repository data and analysis results "
        "for further investigation or reporting."
    )

    exports = [
        (
            "Raw Issues",
            "raw_dataset",
            "raw_issues.csv"
        ),
        (
            "Ranked Issues",
            "ranked_issues",
            "ranked_issues.csv"
        ),
        (
            "Duplicate Candidates",
            "duplicate_candidates",
            "duplicate_candidates.csv"
        ),
        (
            "Scored Issues",
            "scored_dataset",
            "scored_issues.csv"
        )
    ]

    columns = st.columns(2)

    for index, (label, state_key, filename) in enumerate(
        exports
    ):

        dataframe = st.session_state.get(state_key)

        if dataframe is None or dataframe.empty:
            continue

        with columns[index % 2]:

            st.download_button(
                label=f"Download {label}",
                data=dataframe_to_csv(dataframe),
                file_name=filename,
                mime="text/csv",
                key=f"export_{state_key}",
                use_container_width=True
            )