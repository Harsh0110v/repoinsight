import pandas as pd
import plotly.express as px
import streamlit as st

from dashboard.session_state import has_completed_analysis


PRIORITY_COLORS = {
    "Low": "#22C55E",
    "Medium": "#EAB308",
    "High": "#F97316",
    "Critical": "#EF4444"
}


def show_chart(figure):
    figure.update_layout(
        font=dict(
            family="Segoe UI, Arial, sans-serif",
            size=14
        ),
        margin=dict(l=20, r=20, t=30, b=20),
        legend_title_text=""
    )

    st.plotly_chart(
        figure,
        use_container_width=True
    )


def render_overview(dataset):
    st.subheader("Repository Health Overview")

    st.write(
        "Understand how active the repository is and "
        "whether unresolved issues require attention."
    )

    open_issues = dataset[dataset["state"] == "open"]

    first, second, third, fourth = st.columns(4)

    first.metric(
        "Total Comments",
        int(dataset["comments_count"].sum()),
        help="Total discussion comments on collected issues."
    )

    second.metric(
        "Total Reactions",
        int(dataset["reactions_count"].sum()),
        help="Community reactions to collected issues."
    )

    average_age = open_issues["issue_age_days"].mean()

    third.metric(
        "Average Open Issue Age",
        f"{average_age:.0f} days"
        if pd.notna(average_age) else "N/A"
    )

    fourth.metric(
        "Inactive Open Issues",
        int(open_issues["is_stale"].sum()),
        help="Open issues not updated for at least 30 days."
    )


def render_distributions(dataset):
    st.subheader("Issue Status and Priority")

    st.write(
        "See how many issues remain unresolved and "
        "which ones may need attention first."
    )

    first, second = st.columns(2)

    with first:
        st.markdown("**Open vs. Closed Issues**")

        status = (
            dataset["state"]
            .value_counts()
            .rename_axis("status")
            .reset_index(name="count")
        )

        figure = px.pie(
            status,
            names="status",
            values="count",
            hole=0.55,
            color="status",
            color_discrete_map={
                "open": "#F97316",
                "closed": "#22C55E"
            }
        )

        show_chart(figure)

        st.caption(
            "Use this chart to understand the proportion "
            "of collected issues that remain unresolved."
        )

    with second:
        st.markdown("**Open Issues by Priority**")

        open_issues = dataset[dataset["state"] == "open"]

        priority = (
            open_issues["priority_level"]
            .value_counts()
            .rename_axis("priority")
            .reset_index(name="count")
        )

        figure = px.bar(
            priority,
            x="priority",
            y="count",
            color="priority",
            text_auto=True,
            color_discrete_map=PRIORITY_COLORS,
            category_orders={
                "priority": [
                    "Critical", "High", "Medium", "Low"
                ]
            },
            labels={
                "priority": "Priority Level",
                "count": "Number of Issues"
            }
        )

        show_chart(figure)

        st.caption(
            "Higher scoring issues may require earlier "
            "investigation. These are heuristic priorities."
        )


def render_activity(dataset):
    st.subheader("Issue Activity Over Time")

    st.write(
        "Identify periods when more issues were reported. "
        "Activity spikes may indicate releases, regressions "
        "or increased community activity."
    )

    activity = dataset.copy()

    activity["month"] = pd.to_datetime(
        activity["created_at"],
        errors="coerce",
        utc=True
    ).dt.strftime("%Y-%m")

    activity = (
        activity.groupby(["month", "state"])
        .size()
        .reset_index(name="count")
    )

    figure = px.bar(
        activity,
        x="month",
        y="count",
        color="state",
        color_discrete_map={
            "open": "#F97316",
            "closed": "#22C55E"
        },
        labels={
            "month": "Month Created",
            "count": "Issues Reported",
            "state": "Current Status"
        }
    )

    show_chart(figure)

    st.caption(
        "Issues are grouped by creation month and "
        "their current status, not their closure month."
    )


def render_engagement(dataset):
    st.subheader("Community Engagement")

    st.write(
        "Discover issues receiving the most community "
        "attention. Frequently discussed issues may "
        "deserve additional investigation."
    )

    top_issues = dataset.nlargest(
        10,
        "total_engagement"
    ).copy()

    top_issues["issue"] = (
        "#" + top_issues["issue_number"].astype(str)
    )

    figure = px.bar(
        top_issues,
        x="total_engagement",
        y="issue",
        orientation="h",
        color="state",
        hover_data=["title"],
        labels={
            "total_engagement": "Comments + Reactions",
            "issue": "Issue Number"
        }
    )

    figure.update_yaxes(autorange="reversed")

    show_chart(figure)

    st.caption(
        "High engagement indicates community interest, "
        "but does not necessarily mean high severity."
    )


def render_labels(dataset):
    st.subheader("Common Issue Categories")

    st.write(
        "Understand the types of work reported in the "
        "repository, such as bugs, documentation and "
        "feature requests."
    )

    labels = (
        dataset["labels"]
        .explode()
        .dropna()
        .value_counts()
        .head(10)
        .rename_axis("label")
        .reset_index(name="count")
    )

    if labels.empty:
        st.info("No issue labels are available.")
        return

    figure = px.bar(
        labels,
        x="count",
        y="label",
        orientation="h",
        text_auto=True,
        labels={
            "count": "Number of Issues",
            "label": "Issue Category"
        }
    )

    figure.update_yaxes(autorange="reversed")

    show_chart(figure)

    st.caption(
        "An issue can have multiple labels, so category "
        "counts may exceed the number of collected issues."
    )


def render():
    st.title("Repository Analytics")

    st.write(
        "Understand your repository beyond individual "
        "issues through visual insights into activity, "
        "workload and community engagement."
    )

    st.info(
        "How this helps you: Identify unresolved work, "
        "spot recurring problem categories and make "
        "better-informed maintenance decisions."
    )

    if not has_completed_analysis():
        st.warning(
            "Analyze a repository using the Repository "
            "Analysis page to unlock these insights."
        )
        return

    dataset = st.session_state.scored_dataset

    st.caption(
        f"Analyzing {len(dataset):,} collected issues from "
        f"{st.session_state.repository_owner}/"
        f"{st.session_state.repository_name}."
    )

    render_overview(dataset)

    st.divider()

    overview, activity, engagement, categories = st.tabs([
        "Status & Priority",
        "Activity Timeline",
        "Community Engagement",
        "Issue Categories"
    ])

    with overview:
        render_distributions(dataset)

    with activity:
        render_activity(dataset)

    with engagement:
        render_engagement(dataset)

    with categories:
        render_labels(dataset)

    st.caption(
        "These insights describe the collected issue sample "
        "and may not represent the entire repository."
    )