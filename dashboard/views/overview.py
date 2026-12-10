import streamlit as st

from dashboard.config import APP_DESCRIPTION
from dashboard.session_state import has_repository_data


def render():
    st.title("RepoInsight")

    st.subheader(APP_DESCRIPTION)

    st.write(
        "Analyze GitHub repositories, identify important "
        "issues, detect potential duplicates and explore "
        "repository activity using data-driven techniques."
    )

    st.divider()

    st.header("Repository Overview")

    first, second, third, fourth = st.columns(4)

    if has_repository_data():
        dataset = st.session_state.raw_dataset

        total = len(dataset)

        open_count = (
            dataset["state"] == "open"
        ).sum()

        closed_count = (
            dataset["state"] == "closed"
        ).sum()

        duplicates = (
            st.session_state.duplicate_candidates
        )

        duplicate_count = (
            len(duplicates)
            if duplicates is not None
            else 0
        )

        first.metric("Total Issues", total)
        second.metric("Open Issues", int(open_count))
        third.metric("Closed Issues", int(closed_count))
        fourth.metric("Duplicate Candidates", duplicate_count)

    else:
        first.metric("Total Issues", "—")
        second.metric("Open Issues", "—")
        third.metric("Closed Issues", "—")
        fourth.metric("Duplicate Candidates", "—")

        st.info(
            "Select Repository Analysis from the "
            "sidebar to get started."
        )

    st.divider()

    st.header("Application Features")

    left, right = st.columns(2)

    with left:
        st.subheader("Repository Analysis")

        st.write(
            "Collect and process GitHub issue data "
            "using the GitHub API."
        )

        st.subheader("Issue Prioritization")

        st.write(
            "Rank open issues using explainable "
            "multi-factor priority scoring."
        )

        st.subheader("Duplicate Detection")

        st.write(
            "Identify potentially related issues "
            "using textual similarity."
        )

    with right:
        st.subheader("Priority Prediction")

        st.write(
            "Predict issue priority using supervised "
            "machine learning models."
        )

        st.subheader("Repository Analytics")

        st.write(
            "Explore issue distributions, engagement "
            "and repository activity."
        )

        st.subheader("Research Evaluation")

        st.write(
            "Explore model comparisons, ablation studies "
            "and cross-repository experiments."
        )

    st.divider()

    st.caption(
        "RepoInsight provides decision support. "
        "Predictions and heuristic scores require "
        "human review."
    )