import plotly.express as px
import streamlit as st

from dashboard.services.prediction_service import (
    PredictionService
)

from dashboard.session_state import (
    has_completed_analysis
)


def render_result(result):
    st.divider()

    st.subheader("Priority Assessment")

    first, second, third = st.columns(3)

    first.metric(
        "ML Predicted Priority",
        result["prediction"]
    )

    second.metric(
        "Detected Text Severity",
        result["detected_severity"]
    )

    third.metric(
        "Recommended Priority",
        result["recommended_priority"]
    )

    if result["priority_adjusted"]:
        st.warning(
            "The risk assessment recommends a higher "
            "priority than the ML model."
        )

    if (
        result["requires_manual_review"]
        or result.get("requires_critical_review", False)
    ):
        st.error(
            "Potential critical risk detected. "
            "Immediate manual verification is recommended."
        )

    st.subheader("Decision Explanation")

    st.write(result["decision_explanation"])

    st.subheader("Recommended Action")

    st.info(result["recommended_action"])

    st.divider()

    st.subheader("Machine Learning Analysis")

    st.metric(
        "Highest Model Probability",
        f"{result['confidence']:.2%}"
    )

    distribution = result["distribution"].copy()

    distribution["percentage"] = (
        distribution["probability"] * 100
    )

    figure = px.bar(
        distribution,
        x="priority",
        y="percentage",
        color="priority",
        text_auto=".2f",
        category_orders={
            "priority": [
                "Low",
                "Medium",
                "High",
                "Critical"
            ]
        },
        color_discrete_map={
            "Low": "#22C55E",
            "Medium": "#EAB308",
            "High": "#F97316",
            "Critical": "#EF4444"
        },
        title="ML Priority Probability Distribution"
    )

    figure.update_layout(
        yaxis_title="Model Probability (%)",
        xaxis_title="Priority Class",
        yaxis_range=[0, 100],
        showlegend=False
    )

    st.plotly_chart(
        figure,
        use_container_width=True
    )

    st.caption(
        "The ML probabilities are not independently "
        "calibrated. The recommended priority uses "
        "a separate rule-based risk assessment and "
        "requires human verification."
    )


def render_text_prediction():
    st.subheader("Text-Based Prediction")

    with st.form("text_prediction_form"):
        title = st.text_input(
            "Issue Title",
            placeholder="Application crashes during startup"
        )

        description = st.text_area(
            "Issue Description",
            height=200
        )

        submitted = st.form_submit_button(
            "Assess Priority",
            type="primary"
        )

    if submitted:
        try:
            with st.spinner("Assessing issue priority..."):
                service = PredictionService()

                result = service.predict_text(
                    title,
                    description
                )

            render_result(result)

        except FileNotFoundError:
            st.error(
                "Text model not found. Run "
                "python export_priority_model.py first."
            )

        except ValueError as error:
            st.error(str(error))


def render_hybrid_prediction():
    st.subheader("Hybrid Priority Prediction")

    st.write(
        "Combine issue text, numerical features "
        "and independent risk assessment."
    )

    if not has_completed_analysis():
        st.info("Analyze a repository first.")
        return

    dataset = st.session_state.featured_dataset

    open_issues = dataset[
        dataset["state"] == "open"
    ]

    if open_issues.empty:
        st.info("No open issues are available.")
        return

    issue_titles = {
        row["issue_id"]: (
            f"#{row['issue_number']} - {row['title']}"
        )
        for _, row in open_issues.iterrows()
    }

    selected_id = st.selectbox(
        "Select an Open Issue",
        options=list(issue_titles.keys()),
        format_func=lambda value: issue_titles[value]
    )

    if st.button(
        "Run Hybrid Assessment",
        type="primary"
    ):
        try:
            with st.spinner("Running hybrid assessment..."):
                service = PredictionService()

                result = service.predict_hybrid(
                    dataset,
                    selected_id,
                    reference_time=(
                        st.session_state.analysis_time
                    )
                )

            st.write(
                f"Issue #{result['issue_number']}: "
                f"{result['title']}"
            )

            render_result(result)

        except FileNotFoundError:
            st.error(
                "Hybrid model not found. Run "
                "python export_hybrid_model.py first."
            )

        except ValueError as error:
            st.error(str(error))


def render():
    st.title("Priority Prediction")

    st.write(
        "Machine learning predictions combined with "
        "explainable risk-aware recommendations."
    )

    st.warning(
        "Predictions and risk indicators support "
        "maintainer decisions. They do not establish "
        "the actual severity of an issue."
    )

    method = st.radio(
        "Prediction Method",
        ["Text Only", "Hybrid"],
        horizontal=True
    )

    st.divider()

    if method == "Text Only":
        render_text_prediction()

    else:
        render_hybrid_prediction()