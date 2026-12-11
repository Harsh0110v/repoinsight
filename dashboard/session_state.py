import streamlit as st

DEFAULT_STATE = {
    "repository_url": "",
    "repository_owner": "",
    "repository_name": "",
    "repository_metadata": None,
    "raw_dataset": None,
    "cleaned_dataset": None,
    "featured_dataset": None,
    "scored_dataset": None,
    "ranked_issues": None,
    "duplicate_candidates": None,
    "analysis_completed": False,
    "analysis_time": None,
    "code_analysis_result": None,
    "code_analysis_repository": "",
    "developer_analysis_result": None,
    "developer_repository_url": "",
    "developer_recommendations": None,
    "developer_issue_title": "",
}

def initialize_session_state():
    for key, value in DEFAULT_STATE.items():
        if key not in st.session_state:
            st.session_state[key] = value


def reset_repository_analysis():
    for key, value in DEFAULT_STATE.items():
        st.session_state[key] = value


def has_repository_data():
    dataset = st.session_state.get("raw_dataset")

    return dataset is not None and not dataset.empty


def has_completed_analysis():
    return (
        st.session_state.get(
            "analysis_completed",
            False
        )
        and has_repository_data()
    )