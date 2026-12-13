import plotly.express as px
import streamlit as st
from src.csv_sanitizer import CSVSanitizer
from src.github_client import GitHubAPIError
from src.csv_sanitizer import CSVSanitizer
from src.code_analysis.repository_code_service import (
    RepositoryCodeService
)


RISK_COLORS = {
    "Low": "#22C55E",
    "Medium": "#EAB308",
    "High": "#F97316",
    "Critical": "#EF4444"
}


def is_test_file(path):
    parts = path.lower().split("/")
    filename = parts[-1]

    return (
        "tests" in parts
        or "test" in parts
        or filename.startswith("test_")
        or filename.endswith("_test.py")
        or filename == "conftest.py"
    )


def render_summary(result):
    collection = result["collection"]
    analysis = result["analysis"]
    dataset = analysis["dataset"]

    st.subheader("Code Health Overview")

    st.caption(
        f"Repository: {collection['repository']} | "
        f"Branch: {collection['branch']}"
    )

    first, second, third, fourth = st.columns(4)

    first.metric(
        "Files Analyzed",
        analysis["files_analyzed"]
    )

    second.metric(
        "High & Critical Risk",
        int(dataset["risk_level"].isin(
            ["High", "Critical"]
        ).sum())
    )

    third.metric(
        "Security Review Required",
        int(dataset["requires_security_review"].sum())
    )

    fourth.metric(
        "Average Risk Score",
        f"{dataset['risk_score'].mean():.1f}/100"
    )

    st.caption(
        f"Analyzed {analysis['files_analyzed']} of "
        f"{collection['available_files']} eligible "
        "Python files reported by the repository tree."
    )

    if collection["tree_truncated"]:
        st.warning(
            "GitHub returned an incomplete repository tree."
        )

    if collection["errors"] or analysis["errors"]:
        st.warning(
            "Some files could not be downloaded or analyzed."
        )

        with st.expander("View Analysis Errors"):
            st.write(
                collection["errors"] + analysis["errors"]
            )


def render_distribution(dataset):
    st.subheader("File Risk Distribution")

    st.write(
        "Identify how many files may require additional "
        "maintenance or security review."
    )

    distribution = (
        dataset["risk_level"]
        .value_counts()
        .rename_axis("risk_level")
        .reset_index(name="files")
    )

    figure = px.bar(
        distribution,
        x="risk_level",
        y="files",
        color="risk_level",
        text_auto=True,
        color_discrete_map=RISK_COLORS,
        category_orders={
            "risk_level": [
                "Low", "Medium", "High", "Critical"
            ]
        },
        labels={
            "risk_level": "Risk Level",
            "files": "Number of Files"
        }
    )

    figure.update_layout(
        showlegend=False,
        font=dict(
            family="Segoe UI, Arial, sans-serif",
            size=14
        )
    )

    st.plotly_chart(
        figure,
        use_container_width=True
    )


def render_file_details(dataset):
    st.subheader("Investigate Individual Files")

    st.write(
        "Select a file to understand its risk score, "
        "potential problems and recommended improvements."
    )

    selected = st.selectbox(
        "Select Source File",
        dataset["relative_path"].tolist()
    )

    file = dataset[
        dataset["relative_path"] == selected
    ].iloc[0]

    first, second, third = st.columns(3)

    first.metric(
        "Risk Score",
        f"{file['risk_score']:.2f}/100"
    )

    second.metric(
        "Risk Level",
        file["risk_level"]
    )

    third.metric(
        "Maintainability",
        f"{file['maintainability_index']:.1f}/100"
    )

    if file["requires_security_review"]:
        st.error(
            "High-severity security findings require "
            "manual verification."
        )

    if file["is_test_file"]:
        st.info(
            "This appears to be a test file. Some findings "
            "may originate from intentional test behavior."
        )

    st.write(file["risk_explanation"])

    st.markdown("**Risk Score Breakdown**")

    st.progress(
        float(file["complexity_contribution"]) / 35,
        text=(
            "Complexity: "
            f"{file['complexity_contribution']}/35 points"
        )
    )

    st.progress(
        float(file["security_contribution"]) / 40,
        text=(
            "Security: "
            f"{file['security_contribution']}/40 points"
        )
    )

    st.progress(
        float(file["quality_contribution"]) / 25,
        text=(
            "Code quality: "
            f"{file['quality_contribution']}/25 points"
        )
    )

    st.markdown("**Recommended Actions**")

    for recommendation in file["recommendations"]:
        st.write(f"- {recommendation}")

    with st.expander(
        f"Security Findings ({file['security_findings']})"
    ):
        if file["security_details"]:
            st.dataframe(
                file["security_details"],
                use_container_width=True,
                hide_index=True
            )

        else:
            st.success("No security findings reported.")

    with st.expander(
        f"Code Quality Findings ({file['quality_findings']})"
    ):
        if file["quality_details"]:
            st.dataframe(
                file["quality_details"],
                use_container_width=True,
                hide_index=True
            )

        else:
            st.success("No code quality findings reported.")


def render_results(result):
    dataset = result["analysis"]["dataset"].copy()

    if dataset.empty:
        st.warning("No files were successfully analyzed.")
        return

    dataset["is_test_file"] = (
        dataset["relative_path"].apply(is_test_file)
    )

    render_summary(result)

    st.divider()

    file_type = st.radio(
        "Filter Files",
        ["All Files", "Non-Test Files", "Test Files"],
        horizontal=True
    )

    if file_type == "Non-Test Files":
        dataset = dataset[~dataset["is_test_file"]]

    elif file_type == "Test Files":
        dataset = dataset[dataset["is_test_file"]]

    if dataset.empty:
        st.info("No files match the selected filter.")
        return

    render_distribution(dataset)

    st.divider()

    st.subheader("Files Requiring Attention")

    st.caption(
        "Files requiring security review appear first, "
        "followed by descending risk scores."
    )

    columns = [
        "risk_rank",
        "relative_path",
        "risk_score",
        "risk_level",
        "requires_security_review",
        "main_risk_factor"
    ]

    st.dataframe(
        dataset[columns],
        use_container_width=True,
        hide_index=True,
        column_config={
            "risk_rank": "Rank",
            "relative_path": "File",
            "risk_score": st.column_config.ProgressColumn(
                "Risk Score",
                min_value=0,
                max_value=100,
                format="%.2f"
            ),
            "risk_level": "Risk Level",
            "requires_security_review": "Security Review",
            "main_risk_factor": "Main Risk Factor"
        }
    )

    st.download_button(
        "Download Code Risk Report",
        data=CSVSanitizer.to_csv(dataset),
        file_name="code_risk_report.csv",
        mime="text/csv"
    )

    st.divider()

    render_file_details(dataset)


def render():
    st.title("Code Risk Analysis")

    st.write(
        "Discover Python files that may contain complex "
        "code, potential security weaknesses or "
        "code quality problems."
    )

    st.info(
        "How this helps you: Identify files that deserve "
        "closer review, prioritize refactoring and "
        "make better maintenance decisions."
    )

    with st.expander("How does code analysis work?"):
        st.markdown("""
**Radon:** Measures code complexity and maintainability.

**Bandit:** Identifies potential security weaknesses.

**Ruff:** Identifies programming and code quality problems.

The findings are combined into a risk score from 0 to 100.
The score is a heuristic maintenance indicator, not a
probability of failure or a confirmed vulnerability.
        """)

    with st.form("code_analysis_form"):
        repository_url = st.text_input(
            "GitHub Repository URL",
            value=(
                st.session_state.code_analysis_repository
                or st.session_state.repository_url
            ),
            placeholder="https://github.com/pallets/flask"
        )

        submitted = st.form_submit_button(
            "Analyze Source Code",
            type="primary"
        )

    st.caption(
        "Supports up to 100 Python files. Analysis may "
        "take several minutes. Downloaded code is never "
        "executed."
    )

    if submitted:
        try:
            with st.spinner(
                "Downloading and analyzing Python files..."
            ):
                service = RepositoryCodeService()

                result = service.analyze_repository(
                    repository_url
                )

            st.session_state.code_analysis_result = result

            st.session_state.code_analysis_repository = (
                repository_url
            )

        except (ValueError, GitHubAPIError, OSError) as error:
            st.error(str(error))

            if st.session_state.code_analysis_result:
                st.warning(
                    "Showing the previous successful analysis."
                )

    result = st.session_state.code_analysis_result

    if result is not None:
        render_results(result)