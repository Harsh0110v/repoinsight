from pathlib import Path

import streamlit as st


FIGURE_DIRECTORY = Path("docs/figures")


EXPERIMENTS = {
    "Training Dataset": {
        "figure": "class_distribution.png",
        "purpose": (
            "Understand the data used to train "
            "the machine learning models."
        ),
        "finding": (
            "The dataset contains 2,061 labeled issues "
            "from Flutter, Angular and Kubernetes."
        ),
        "meaning": (
            "The models learn from real maintainer "
            "decisions, but some priority classes "
            "have more examples than others."
        )
    },

    "Model Performance": {
        "figure": "original_model_comparison.png",
        "purpose": (
            "Compare different approaches to "
            "automatic issue prioritization."
        ),
        "finding": (
            "Logistic Regression achieved 62.86% "
            "accuracy on the original test dataset."
        ),
        "meaning": (
            "Machine learning can support issue triage, "
            "but its predictions should not replace "
            "maintainer judgment."
        )
    },

    "Model Reliability": {
        "figure": "cross_validation.png",
        "purpose": (
            "Check whether model performance remains "
            "consistent across different data splits."
        ),
        "finding": (
            "The hybrid model achieved a mean Macro F1 "
            "of 63.36%, compared with 62.11% for "
            "the text-only model."
        ),
        "meaning": (
            "Combining issue text and numerical features "
            "provided a small improvement during validation."
        )
    },

    "Importance of Risk Factors": {
        "figure": "ablation_study.png",
        "purpose": (
            "Investigate which numerical factors "
            "contribute to priority classification."
        ),
        "finding": (
            "No single numerical factor was sufficient "
            "to reliably predict all priority classes."
        ),
        "meaning": (
            "Issue age, severity and engagement should "
            "be considered together rather than treated "
            "as independent proof of urgency."
        )
    },

    "Performance on New Repositories": {
        "figure": "cross_repository.png",
        "purpose": (
            "Test whether models trained on certain "
            "repositories work well on unseen repositories."
        ),
        "finding": (
            "Performance decreased substantially "
            "when evaluating unseen repositories."
        ),
        "meaning": (
            "Different projects follow different priority "
            "policies. Predictions on new repositories "
            "require particular caution."
        )
    }
}


def render_experiment():
    st.subheader("Explore Research Experiments")

    selected = st.selectbox(
        "What would you like to understand?",
        options=list(EXPERIMENTS.keys())
    )

    experiment = EXPERIMENTS[selected]

    st.markdown("**What does this experiment test?**")

    st.write(experiment["purpose"])

    figure_path = (
        FIGURE_DIRECTORY / experiment["figure"]
    )

    if figure_path.exists():
        st.image(
            str(figure_path),
            use_container_width=True
        )

    else:
        st.warning(
            "Research figure unavailable. Run "
            "python generate_research_visualizations.py."
        )

    st.markdown("**What did we discover?**")

    st.write(experiment["finding"])

    st.markdown("**What does this mean for you?**")

    st.write(experiment["meaning"])


def render_model_comparison():
    st.subheader("Alternative Machine Learning Models")

    st.write(
        "We tested additional algorithms to determine "
        "whether they could improve priority predictions."
    )

    st.table([
        {
            "Model": "Linear SVM",
            "Accuracy": "65.31%",
            "Macro F1": "62.19%"
        },
        {
            "Model": "Logistic Regression",
            "Accuracy": "64.65%",
            "Macro F1": "62.11%"
        },
        {
            "Model": "Word + Character LR",
            "Accuracy": "64.22%",
            "Macro F1": "61.68%"
        }
    ])

    st.caption(
        "Five-fold cross-validation on training data."
    )

    st.info(
        "Logistic Regression was retained because the "
        "alternative models did not provide a substantial "
        "improvement."
    )

    with st.expander("What do these performance metrics mean?"):
        st.markdown("""
**Accuracy:** The percentage of issues assigned
the correct historical priority label.

**Macro F1:** Measures classification performance
while giving equal importance to every priority class.

**Cross-validation:** Repeatedly trains and evaluates
models on different portions of the training dataset.

Higher values generally indicate better performance,
but they do not guarantee correct individual predictions.
        """)


def render():
    st.title("Research Evaluation")

    st.write(
        "Understand how RepoInsight was developed, "
        "tested and evaluated using real GitHub issues."
    )

    st.info(
        "How this helps you: Understand how reliable "
        "the predictions are, why certain algorithms "
        "were selected and when human review is necessary."
    )

    first, second, third, fourth = st.columns(4)

    first.metric("Research Issues", "2,061")
    second.metric("Training Issues", "1,649")
    third.metric("Test Issues", "412")
    fourth.metric("Test Accuracy", "62.86%")

    st.caption(
        "Test accuracy refers to the original "
        "text-only Logistic Regression model."
    )

    st.divider()

    experiments, models, limitations = st.tabs([
        "Research Experiments",
        "Model Comparison",
        "Reliability & Limitations"
    ])

    with experiments:
        render_experiment()

    with models:
        render_model_comparison()

    with limitations:
        st.subheader("When Should You Trust the Predictions?")

        st.markdown("""
RepoInsight is designed to assist software maintainers,
not make final decisions independently.

- Predictions may be less reliable on unfamiliar repositories.
- Short issue descriptions can lead to incorrect predictions.
- Security risks and data loss require human verification.
- Model probabilities are not guaranteed confidence levels.
- Risk-aware recommendations may produce false alarms.
- The combined decision policy needs independent evaluation.
        """)

        st.subheader("Technical Research Documentation")

        findings_path = Path("docs/research_findings.md")

        if findings_path.exists():
            with st.expander("Read Full Research Findings"):
                st.markdown(
                    findings_path.read_text(encoding="utf-8")
                )