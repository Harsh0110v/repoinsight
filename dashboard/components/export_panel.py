import streamlit as st

from dashboard.session_state import has_completed_analysis


def dataframe_to_csv(dataframe):
    return dataframe.to_csv(
        index=False
    ).encode("utf-8-sig")


def render():
    if not has_completed_analysis():
        return

    st.divider()

    st.subheader("Export Analysis Results")

    repository = (
        f"{st.session_state.repository_owner}_"
        f"{st.session_state.repository_name}"
    )

    exports = [
        (
            "Collected Issues",
            st.session_state.raw_dataset,
            "collected_issues"
        ),
        (
            "Ranked Open Issues",
            st.session_state.ranked_issues,
            "ranked_issues"
        ),
        (
            "Duplicate Candidates",
            st.session_state.duplicate_candidates,
            "duplicate_candidates"
        ),
        (
            "Complete Scored Dataset",
            st.session_state.scored_dataset,
            "scored_dataset"
        )
    ]

    columns = st.columns(2)

    for index, (label, dataset, suffix) in enumerate(exports):
        with columns[index % 2]:

            if dataset is None or dataset.empty:
                st.caption(f"{label}: No records available.")
                continue

            st.download_button(
                label=f"Download {label}",
                data=dataframe_to_csv(dataset),
                file_name=f"{repository}_{suffix}.csv",
                mime="text/csv",
                key=f"export_{suffix}",
                use_container_width=True
            )