import streamlit as st

from dashboard.services.repository_service import RepositoryService
from dashboard.session_state import has_completed_analysis
from src.github_client import GitHubAPIError


def render():
    st.title("Repository Analysis")

    st.write(
        "Collect and analyze issues from a GitHub repository."
    )

    with st.form("repository_analysis_form"):
        repository_url = st.text_input(
            "GitHub Repository URL",
            value=st.session_state.repository_url,
            placeholder="https://github.com/pallets/flask"
        )

        left, right = st.columns(2)

        max_pages = left.slider(
            "Maximum API Pages",
            min_value=1,
            max_value=10,
            value=5
        )

        duplicate_threshold = right.slider(
            "Duplicate Similarity Threshold",
            min_value=0.50,
            max_value=1.00,
            value=0.50,
            step=0.05
        )

        st.caption(
            "Each API page contains up to 100 records. "
            "Pull requests are excluded from issue analysis."
        )

        submitted = st.form_submit_button(
            "Analyze Repository",
            type="primary"
        )

    if submitted:
        if not repository_url.strip():
            st.error("Please enter a GitHub repository URL.")

        else:
            try:
                with st.spinner(
                    "Collecting and analyzing repository issues..."
                ):
                    service = RepositoryService()

                    result = service.analyze_repository(
                        repository_url.strip(),
                        max_pages=max_pages,
                        duplicate_threshold=duplicate_threshold
                    )

                    for key, value in result.items():
                        st.session_state[key] = value

                st.success(
                    "Repository analysis completed successfully."
                )

            except (ValueError, GitHubAPIError) as error:
                st.error(str(error))

                if has_completed_analysis():
                    st.warning(
                        "The previous successful analysis "
                        "has been retained."
                    )

    if not has_completed_analysis():
        return

    metadata = st.session_state.repository_metadata
    dataset = st.session_state.cleaned_dataset

    st.divider()

    st.header(
        f"{st.session_state.repository_owner}/"
        f"{st.session_state.repository_name}"
    )

    st.write(
        metadata.get("description")
        or "No repository description available."
    )

    first, second, third, fourth = st.columns(4)

    first.metric(
        "Stars",
        f"{metadata.get('stargazers_count', 0):,}"
    )

    second.metric(
        "Forks",
        f"{metadata.get('forks_count', 0):,}"
    )

    third.metric(
        "Language",
        metadata.get("language") or "Unknown"
    )

    fourth.metric(
        "Collected Issues",
        len(dataset)
    )

    st.divider()

    st.subheader("Analysis Summary")

    first, second, third, fourth = st.columns(4)

    first.metric(
        "Open Issues",
        int((dataset["state"] == "open").sum())
    )

    second.metric(
        "Closed Issues",
        int((dataset["state"] == "closed").sum())
    )

    third.metric(
        "Ranked Issues",
        len(st.session_state.ranked_issues)
    )

    fourth.metric(
        "Duplicate Candidates",
        len(st.session_state.duplicate_candidates)
    )

    st.caption(
        "Issue statistics represent the collected sample, "
        "not the complete repository history."
    )

    st.subheader("Collected Issues")

    columns = [
        "issue_number",
        "title",
        "state",
        "comments_count",
        "reactions_count",
        "labels_count",
        "url"
    ]

    st.dataframe(
        dataset[columns],
        hide_index=True,
        use_container_width=True,
        column_config={
            "issue_number": "Issue Number",
            "title": "Title",
            "state": "State",
            "comments_count": "Comments",
            "reactions_count": "Reactions",
            "labels_count": "Labels",
            "url": st.column_config.LinkColumn(
                "GitHub Issue"
            )
        }
    )

    st.caption(
        f"Analysis time: {st.session_state.analysis_time}"
    )