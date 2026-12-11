from src.code_analysis.analysis_pipeline import (
    CodeAnalysisPipeline
)


def main():
    pipeline = CodeAnalysisPipeline()

    result = pipeline.run("src")

    dataset = result["dataset"]

    print("\nCode Risk Analysis")
    print("=" * 60)

    print("Files collected:", result["files_collected"])
    print("Files analyzed:", result["files_analyzed"])
    print("Failed files:", result["failed_files"])

    if dataset.empty:
        print("No files successfully analyzed.")

    else:
        print("\nRisk Distribution:")

        print(dataset["risk_level"].value_counts())

        print("\nTop 10 Risky Files:")

        columns = [
            "risk_rank",
            "relative_path",
            "risk_score",
            "risk_level",
            "main_risk_factor"
        ]

        print(
            dataset[columns]
            .head(10)
            .to_string(index=False)
        )

        print("\nSecurity Review Required:")

        print(
            dataset["requires_security_review"].sum()
        )

    if result["errors"]:
        print("\nAnalysis Errors:")

        for error in result["errors"]:
            print(error)


if __name__ == "__main__":
    main()