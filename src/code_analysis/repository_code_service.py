from tempfile import TemporaryDirectory

from src.code_analysis.github_source_collector import (
    GitHubSourceCollector
)

from src.code_analysis.analysis_pipeline import (
    CodeAnalysisPipeline
)


class RepositoryCodeService:

    def __init__(self):
        self.collector = GitHubSourceCollector()
        self.pipeline = CodeAnalysisPipeline()

    def analyze_repository(self, repository_url):

        with TemporaryDirectory(
            prefix="repoinsight_"
        ) as directory:

            collection = self.collector.collect(
                repository_url,
                directory
            )

            if collection["downloaded_files"] == 0:
                raise ValueError(
                    "No supported Python files were collected."
                )

            analysis = self.pipeline.run(directory)

            dataset = analysis["dataset"]

            if "file_path" in dataset.columns:
                analysis["dataset"] = dataset.drop(
                    columns=["file_path"]
                )

            return {
                "collection": collection,
                "analysis": analysis
            }