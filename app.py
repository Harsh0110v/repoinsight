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

from dashboard.components import export_panel
from dashboard.components.styles import apply_styles

from dashboard.views import (
    overview,
    repository_analysis,
    issue_prioritization,
    duplicate_detection,
    priority_prediction,
    repository_analytics,
    code_risk_analysis,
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
            label_visibility="collapsed"
        )

        st.divider()

        if st.session_state.repository_name:
            st.caption("Active Repository")

            st.write(
                f"{st.session_state.repository_owner}/"
                f"{st.session_state.repository_name}"
            )

        if st.button(
            "Reset Analysis",
            use_container_width=True
        ):
            reset_repository_analysis()
            st.rerun()

        st.divider()

        st.caption(f"Version {APP_VERSION}")

        st.caption("University Research Project")

    renderer = PAGE_RENDERERS.get(selected_page)

    if renderer:
        renderer()

    else:
        st.error("Selected page is unavailable.")

    if selected_page == "Repository Analysis":
        export_panel.render()


if __name__ == "__main__":
    main()