import streamlit as st

from dashboard.config import (
    APP_NAME,
    APP_VERSION,
    NAVIGATION_PAGES
)

from dashboard.session_state import (
    initialize_session_state,
    reset_repository_analysis
)

from dashboard.components.styles import apply_styles
from dashboard.components import export_panel

from dashboard.views import (
    overview,
    repository_analysis,
    issue_prioritization,
    duplicate_detection,
    priority_prediction,
    repository_analytics,
    code_risk_analysis,
    developer_recommendation,
    research_evaluation
)


st.set_page_config(
    page_title=APP_NAME,
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


PAGE_RENDERERS = {
    "Overview": overview.render,
    "Repository Analysis": repository_analysis.render,
    "Issue Prioritization": issue_prioritization.render,
    "Duplicate Detection": duplicate_detection.render,
    "Priority Prediction": priority_prediction.render,
    "Repository Analytics": repository_analytics.render,
    "Code Risk Analysis": code_risk_analysis.render,
    "Developer Recommendations": developer_recommendation.render,
    "Research Evaluation": research_evaluation.render
}


def main():

    apply_styles()

    initialize_session_state()

    with st.sidebar:

        st.title(APP_NAME)

        st.caption("GitHub Issue Intelligence")

        st.divider()

        selected_page = st.radio(
            "Navigation",
            NAVIGATION_PAGES,
            key="navigation_page"
        )

        st.divider()

        repository_url = st.session_state.get(
            "repository_url", ""
        )

        if repository_url:

            st.markdown("### Active Repository")

            st.write(repository_url)

        else:

            st.caption("No repository analyzed yet.")

        if st.button(
            "Reset Analysis",
            use_container_width=True
        ):

            reset_repository_analysis()

            st.rerun()

        st.divider()

        st.caption(f"Version {APP_VERSION}")

        st.caption("University Research Project")

    renderer = PAGE_RENDERERS.get(
        selected_page,
        overview.render
    )

    renderer()

    if selected_page == "Repository Analysis":

        export_panel.render()


if __name__ == "__main__":
    main()