import pandas as pd
import plotly.express as px
import streamlit as st

from dashboard.session_state import has_completed_analysis


PRIORITY_LEVELS = [
    "Critical",
    "High",
    "Medium",
    "Low",
    "Unknown"
]


FACTOR_COLUMNS = {
    "severity_contribution": "Severity",
    "engagement_contribution": "Engagement",
    "age_contribution": "Issue Age",
    "inactivity_contribution": "Inactivity",
    "repository_contribution": "Repository Context"
}


def render():
    st.title("Issue Prioritization")

    st.write(
        "Explore ranked open issues using explainable "
        "multi-factor priority scoring."
    )

    if not has_completed_analysis():
        st.info("Analyze a repository first.")
        return

    dataset = st.session_state.ranked_issues.copy()

    if dataset.empty:
        st.info("No open issues were found in the collected sample.")
        return

    first, second, third, fourth = st.columns(4)

    first.metric("Ranked Issues", len(dataset))

    second.metric(
        "High Priority",
        int((dataset["priority_level"] == "High").sum())
    )

    third.metric(
        "Critical Priority",
        int((dataset["priority_level"] == "Critical").sum())
    )

    fourth.metric(
        "Critical Review Flags",
        int(dataset["requires_critical_review"].sum())
    )

    st.divider()

    st.subheader("Filter Issues")

    left, right = st.columns(2)

    selected_priorities = left.multiselect(
        "Priority Levels",
        options=PRIORITY_LEVELS,
        default=PRIORITY_LEVELS
    )

    search_text = right.text_input(
        "Search Issue Title",
        placeholder="Search issues..."
    )

    critical_only = st.checkbox(
        "Show only issues requiring critical review"
    )

    filtered = dataset[
        dataset["priority_level"].isin(
            selected_priorities
        )
    ].copy()

    if search_text.strip():
        filtered = filtered[
            filtered["title"].str.contains(
                search_text.strip(),
                case=False,
                regex=False,
                na=False
            )
        ]

    if critical_only:
        filtered = filtered[
            filtered["requires_critical_review"] == 1
        ]

    st.caption(
        f"Showing {len(filtered)} of {len(dataset)} open issues."
    )

    if filtered.empty:
        st.warning("No issues match the selected filters.")
        return

    columns = [
        "priority_rank",
        "issue_number",
        "title",
        "priority_score",
        "priority_level",
        "requires_critical_review",
        "top_priority_factor",
        "url"
    ]

    st.dataframe(
        filtered[columns],
        hide_index=True,
        use_container_width=True,
        column_config={
            "priority_rank": "Rank",
            "issue_number": "Issue",
            "title": "Title",
            "priority_score": st.column_config.ProgressColumn(
                "Priority Score",
                min_value=0,
                max_value=100,
                format="%.2f"
            ),
            "priority_level": "Priority",
            "requires_critical_review": "Review Flag",
            "top_priority_factor": "Main Factor",
            "url": st.column_config.LinkColumn("GitHub")
        }
    )

    st.divider()

    st.subheader("Issue Explanation")

    issue_ids = filtered["issue_id"].tolist()

    issue_titles = {
        row["issue_id"]: (
            f"#{row['issue_number']} - {row['title']}"
        )
        for _, row in filtered.iterrows()
    }

    selected_id = st.selectbox(
        "Select an Issue",
        options=issue_ids,
        format_func=lambda issue_id: issue_titles[issue_id]
    )

    issue = filtered[
        filtered["issue_id"] == selected_id
    ].iloc[0]

    first, second, third = st.columns(3)

    first.metric(
        "Priority Score",
        f"{issue['priority_score']:.2f}/100"
    )

    second.metric(
        "Priority Level",
        issue["priority_level"]
    )

    third.metric(
        "Overall Rank",
        int(issue["priority_rank"])
    )

    if issue["requires_critical_review"] == 1:
        st.warning(
            "Potential critical severity detected. "
            "Manual verification is required."
        )

    st.write(issue["priority_explanation"])

    contributions = pd.DataFrame({
        "Factor": list(FACTOR_COLUMNS.values()),
        "Contribution": [
            issue[column]
            for column in FACTOR_COLUMNS
        ]
    })

    figure = px.bar(
        contributions,
        x="Contribution",
        y="Factor",
        orientation="h",
        text_auto=".2f",
        title="Priority Score Contributions"
    )

    figure.update_layout(
        yaxis_title=None,
        xaxis_title="Contribution Points"
    )

    st.plotly_chart(
        figure,
        use_container_width=True
    )

    st.subheader("Recommended Action")

    st.info(issue["recommended_action"])

    st.link_button(
        "View Issue on GitHub",
        issue["url"]
    )

    st.caption(
        "These scores are heuristic estimates, not validated "
        "probabilities of issue urgency."
    )