import streamlit as st


def navigate_to(page):
    st.session_state["navigation_page"] = page


def render():

    st.title("RepoInsight")

    st.subheader(
        "Intelligent GitHub Issue Prioritization "
        "and Repository Analytics"
    )

    st.write(
        "RepoInsight is a data-driven application designed "
        "to help software development teams analyze GitHub "
        "repositories, prioritize issues, identify duplicate "
        "reports, assess code risks and recommend potential "
        "contributors."
    )

    st.info(
        "Get started by selecting a feature below or "
        "using the navigation menu in the sidebar."
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Application Features", "8")
    col2.metric("Priority Levels", "4")
    col3.metric("Priority Risk Factors", "5")
    col4.metric("Research Dataset", "2,061")

    st.divider()

    st.subheader("Application Features")

    st.write(
        "Explore the capabilities of RepoInsight by "
        "selecting one of the features below."
    )

    features = [
        (
            "Repository Analysis",
            "Collect and analyze GitHub repository data, "
            "issue information and repository statistics."
        ),
        (
            "Issue Prioritization",
            "Identify important issues using an explainable "
            "multi-factor priority scoring algorithm."
        ),
        (
            "Duplicate Detection",
            "Discover potentially duplicate GitHub issues "
            "using TF-IDF and cosine similarity."
        ),
        (
            "Priority Prediction",
            "Predict issue priority using machine learning "
            "and severity-based recommendations."
        ),
        (
            "Repository Analytics",
            "Explore issue trends, community engagement, "
            "activity timelines and repository statistics."
        ),
        (
            "Code Risk Analysis",
            "Identify code complexity, potential security "
            "vulnerabilities and code quality concerns."
        ),
        (
            "Developer Recommendations",
            "Find potential contributors based on historical "
            "issue participation and textual similarity."
        ),
        (
            "Research Evaluation",
            "Explore machine learning performance, research "
            "experiments, comparative analysis and limitations."
        )
    ]

    columns = st.columns(2)

    for index, (name, description) in enumerate(features):

        with columns[index % 2]:

            with st.container(border=True):

                st.markdown(f"### {name}")

                st.write(description)

                st.button(
                    f"Open {name}",
                    key=f"overview_feature_{index}",
                    use_container_width=True,
                    on_click=navigate_to,
                    args=(name,)
                )

    st.divider()

    st.subheader("About RepoInsight")

    st.write(
        "RepoInsight combines data science, machine learning "
        "and software engineering techniques to support "
        "repository maintenance and informed decision-making."
    )

    st.caption(
        "University Research Project | "
        "Data Science and Software Engineering"
    )

    st.warning(
        "RepoInsight provides decision-support recommendations. "
        "Its predictions, risk scores and developer recommendations "
        "should be reviewed by human maintainers before making "
        "important decisions."
    )