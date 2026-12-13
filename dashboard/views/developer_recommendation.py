import pandas as pd
import plotly.express as px
import streamlit as st
from src.csv_sanitizer import CSVSanitizer
from src.github_client import GitHubAPIError
from src.developer_analysis.developer_service import (
    DeveloperService
)


def render_profile_summary(result):

    st.subheader("Repository Developer Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Contributors",
        result["contributors"]
    )

    col2.metric(
        "Participation Records",
        result["participation_records"]
    )

    col3.metric(
        "Contributors with History",
        result["experienced_contributors"]
    )

    col4.metric(
        "History Coverage",
        f"{result['history_coverage']}%"
    )

    if result["history_coverage"] < 20:

        st.warning(
            "Historical coverage is limited. "
            "Recommendations represent only contributors "
            "with observed issue participation."
        )

    profiles = result["profiles"]

    experienced = profiles[
        profiles["historical_issues"] > 0
    ].sort_values(
        "historical_issues",
        ascending=False
    )

    if experienced.empty:
        st.info("No historical participation was found.")
        return

    with st.expander("Explore Developer Profiles"):

        st.dataframe(
            experienced[[
                "username",
                "historical_issues",
                "authored_issues",
                "assigned_issues",
                "commented_issues",
                "recent_issues",
                "expertise_labels"
            ]],
            hide_index=True,
            use_container_width=True
        )

        figure = px.bar(
            experienced.head(10),
            x="historical_issues",
            y="username",
            orientation="h",
            labels={
                "historical_issues": "Historical Issues",
                "username": "Developer"
            },
            title="Observed Issue Participation"
        )

        figure.update_layout(
            yaxis={"categoryorder": "total ascending"},
            font={"size": 14}
        )

        st.plotly_chart(
            figure,
            use_container_width=True
        )


def render_recommendations(recommendations):

    st.subheader("Recommended Developers")

    if recommendations.empty:

        st.info(
            "No contributors with matching historical "
            "issue evidence were found."
        )

        return

    st.caption(
        "Scores represent heuristic suitability, "
        "not the probability of successful resolution."
    )

    if recommendations["expertise_similarity"].max() < 0.10:

        st.warning(
            "Textual similarity is low for all candidates. "
            "Treat these recommendations as weak leads "
            "rather than confirmed expertise matches."
        )

    display = recommendations[[
        "recommendation_rank",
        "username",
        "recommendation_score",
        "expertise_similarity",
        "historical_issues",
        "recent_issues"
    ]].copy()

    display["expertise_similarity"] *= 100

    display.columns = [
        "Rank",
        "Developer",
        "Suitability Score",
        "Text Similarity (%)",
        "Historical Issues",
        "Recent Issues"
    ]

    st.dataframe(
        display.round(2),
        hide_index=True,
        use_container_width=True
    )

    figure = px.bar(
        recommendations,
        x="recommendation_score",
        y="username",
        orientation="h",
        labels={
            "recommendation_score": "Suitability Score",
            "username": "Developer"
        },
        title="Developer Recommendation Ranking"
    )

    figure.update_layout(
        xaxis_range=[0, 100],
        yaxis={"categoryorder": "total ascending"},
        font={"size": 14}
    )

    st.plotly_chart(
        figure,
        use_container_width=True
    )

    st.subheader("Understand the Recommendation")

    selected = st.selectbox(
        "Select a developer",
        recommendations["username"].tolist()
    )

    developer = recommendations[
        recommendations["username"] == selected
    ].iloc[0]

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Suitability Score",
        f"{developer['recommendation_score']:.2f}/100"
    )

    col2.metric(
        "Text Similarity",
        f"{developer['expertise_similarity'] * 100:.2f}%"
    )

    col3.metric(
        "Historical Issues",
        int(developer["historical_issues"])
    )

    st.write(developer["recommendation_explanation"])

    factors = {
        "Expertise": (
            developer["expertise_contribution"], 45
        ),
        "Experience": (
            developer["experience_contribution"], 25
        ),
        "Recent Participation": (
            developer["activity_contribution"], 20
        ),
        "Contributions": (
            developer["contributions_contribution"], 10
        )
    }

    st.markdown("#### Score Breakdown")

    for name, (value, maximum) in factors.items():

        st.progress(
            float(value / maximum),
            text=f"{name}: {value:.2f} / {maximum}"
        )

    st.markdown("#### Supporting Evidence")

    for reason in developer["recommendation_reasons"]:
        st.write(f"• {reason}")

    if developer["expertise_labels"]:

        st.write(
            "Historical issue categories:",
            ", ".join(developer["expertise_labels"])
        )

    st.link_button(
        "View GitHub Profile",
        developer["profile_url"]
    )

    st.download_button(
        "Download Recommendations",
        data=CSVSanitizer.to_csv(display),
        file_name="developer_recommendations.csv",
        mime="text/csv"
    )


def render():

    st.title("Developer Recommendations")

    st.write(
        "Identify contributors who may be suitable "
        "for investigating a GitHub issue based on "
        "their historical repository participation."
    )

    st.info(
        "How this helps you: Find potential collaborators, "
        "compare their historical experience and understand "
        "why each developer was recommended."
    )

    default_url = (
        st.session_state.get("developer_repository_url")
        or st.session_state.get("repository_url")
        or ""
    )

    with st.form("developer_profile_form"):

        repository_url = st.text_input(
            "GitHub Repository URL",
            value=default_url,
            placeholder="https://github.com/owner/repository"
        )

        submitted = st.form_submit_button(
            "Analyze Developer Profiles"
        )

    if submitted:

        if not repository_url.strip():

            st.error("Please enter a repository URL.")

        else:

            try:

                with st.spinner(
                    "Collecting contributors and historical "
                    "issue discussions. This may take a minute..."
                ):

                    service = DeveloperService()

                    result = service.build_repository_profiles(
                        repository_url.strip()
                    )

                st.session_state.developer_analysis_result = result

                st.session_state.developer_repository_url = (
                    repository_url.strip()
                )

                st.session_state.developer_recommendations = None

                st.success("Developer profiles collected.")

            except (ValueError, GitHubAPIError) as error:

                st.error(str(error))

    result = st.session_state.get(
        "developer_analysis_result"
    )

    if result is None:

        st.info(
            "Analyze a repository to begin."
        )

        return

    st.caption(
        f"Analyzed repository: {result['repository']}"
    )

    render_profile_summary(result)

    st.divider()

    st.subheader("Find Developers for an Issue")

    with st.form("developer_recommendation_form"):

        issue_title = st.text_input(
            "Issue Title",
            placeholder="Describe the issue briefly"
        )

        issue_body = st.text_area(
            "Issue Description",
            height=160,
            placeholder="Provide technical details..."
        )

        top_n = st.slider(
            "Maximum Recommendations",
            min_value=1,
            max_value=5,
            value=5
        )

        recommend = st.form_submit_button(
            "Recommend Developers"
        )

    if recommend:

        try:

            service = DeveloperService()

            recommendations = service.recommend_developers(
                issue_title,
                issue_body,
                result["profiles"],
                top_n
            )

            st.session_state.developer_recommendations = (
                recommendations
            )

            st.session_state.developer_issue_title = (
                issue_title
            )

        except ValueError as error:

            st.error(str(error))

    recommendations = st.session_state.get(
        "developer_recommendations"
    )

    if recommendations is not None:

        st.caption(
            "Recommendations for: "
            + st.session_state.get(
                "developer_issue_title", ""
            )
        )

        render_recommendations(recommendations)

    st.divider()

    st.caption(
        "Research limitations: Recommendations use sampled "
        "closed issues and public contributor information. "
        "Issue participation does not prove technical expertise, "
        "and developer availability is unknown. Recent "
        "participation is estimated using issue closure dates."
    )