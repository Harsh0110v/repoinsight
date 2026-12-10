import streamlit as st

from dashboard.session_state import has_completed_analysis


def render():
    st.title("Duplicate Detection")

    st.write(
        "Identify potentially duplicate or related GitHub "
        "issues using TF-IDF and cosine similarity."
    )

    if not has_completed_analysis():
        st.info("Analyze a repository first.")
        return

    dataset = st.session_state.duplicate_candidates.copy()

    if dataset.empty:
        st.success(
            "No duplicate candidates were detected "
            "at the configured similarity threshold."
        )

        st.caption(
            "This does not guarantee that the repository "
            "contains no duplicate issues."
        )

        return

    first, second, third = st.columns(3)

    first.metric(
        "Duplicate Candidates",
        len(dataset)
    )

    second.metric(
        "Strong or Very Strong Matches",
        int((dataset["similarity_score"] >= 0.70).sum())
    )

    third.metric(
        "Highest Similarity",
        f"{dataset['similarity_score'].max():.2%}"
    )

    st.divider()

    minimum_similarity = st.slider(
        "Filter Minimum Similarity",
        min_value=0.50,
        max_value=1.00,
        value=0.50,
        step=0.05
    )

    filtered = dataset[
        dataset["similarity_score"] >= minimum_similarity
    ].copy()

    st.caption(
        "This filter operates on previously detected candidates. "
        "It does not rerun duplicate detection."
    )

    if filtered.empty:
        st.warning(
            "No candidates match the selected threshold."
        )
        return

    filtered["similarity_percentage"] = (
        filtered["similarity_score"] * 100
    )

    columns = [
        "issue_number",
        "issue_title",
        "matched_issue_number",
        "matched_issue_title",
        "matched_issue_state",
        "similarity_percentage",
        "duplicate_level"
    ]

    st.dataframe(
        filtered[columns],
        hide_index=True,
        use_container_width=True,
        column_config={
            "issue_number": "Issue",
            "issue_title": "Issue Title",
            "matched_issue_number": "Matched Issue",
            "matched_issue_title": "Matched Title",
            "matched_issue_state": "Matched State",
            "similarity_percentage": (
                st.column_config.ProgressColumn(
                    "Similarity",
                    min_value=0,
                    max_value=100,
                    format="%.2f%%"
                )
            ),
            "duplicate_level": "Match Level"
        }
    )

    st.divider()

    st.subheader("Candidate Details")

    filtered = filtered.reset_index(drop=True)

    selected_index = st.selectbox(
        "Select a Candidate Pair",
        options=list(filtered.index),
        format_func=lambda index: (
            f"#{filtered.loc[index, 'issue_number']} "
            f"and "
            f"#{filtered.loc[index, 'matched_issue_number']}"
        )
    )

    candidate = filtered.loc[selected_index]

    left, right = st.columns(2)

    with left:
        st.subheader(
            f"Issue #{candidate['issue_number']}"
        )

        st.write(candidate["issue_title"])

        st.link_button(
            "Open Original Issue",
            candidate["issue_url"]
        )

    with right:
        st.subheader(
            f"Issue #{candidate['matched_issue_number']}"
        )

        st.write(candidate["matched_issue_title"])

        st.caption(
            f"State: {candidate['matched_issue_state']}"
        )

        st.link_button(
            "Open Matched Issue",
            candidate["matched_issue_url"]
        )

    st.metric(
        "Textual Similarity",
        f"{candidate['similarity_score']:.2%}"
    )

    st.write(candidate["duplicate_explanation"])

    st.subheader("Recommendation")

    st.info(candidate["duplicate_recommendation"])

    st.caption(
        "Textual similarity does not establish that two "
        "issues are confirmed duplicates."
    )