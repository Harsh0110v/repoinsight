import subprocess

import pandas as pd

from src.code_analysis.file_collector import FileCollector
from src.code_analysis.complexity_analyzer import ComplexityAnalyzer
from src.code_analysis.security_analyzer import SecurityAnalyzer
from src.code_analysis.quality_analyzer import QualityAnalyzer
from src.code_analysis.risk_scorer import RiskScorer
from src.code_analysis.risk_classifier import RiskClassifier
from src.code_analysis.risk_explainer import RiskExplainer


class CodeAnalysisPipeline:

    def __init__(self):
        self.collector = FileCollector()
        self.complexity = ComplexityAnalyzer()
        self.security = SecurityAnalyzer()
        self.quality = QualityAnalyzer()
        self.scorer = RiskScorer()
        self.classifier = RiskClassifier()
        self.explainer = RiskExplainer()

    def analyze_file(self, file):
        path = file["file_path"]

        metrics = {
            **file,
            **self.complexity.analyze_file(path),
            **self.security.analyze_file(path),
            **self.quality.analyze_file(path)
        }

        metrics.update(
            self.scorer.calculate_score(metrics)
        )

        metrics["risk_level"] = self.classifier.classify(
            metrics["risk_score"]
        )

        metrics.update(
            self.explainer.explain(metrics)
        )

        return metrics

    def run(self, directory):
        files = self.collector.collect_files(directory)

        results = []
        errors = []

        for file in files:
            try:
                results.append(
                    self.analyze_file(file)
                )

            except (
                OSError,
                SyntaxError,
                ValueError,
                RuntimeError,
                subprocess.SubprocessError
            ) as error:

                errors.append({
                    "file": file["relative_path"],
                    "error": str(error)
                })

        dataset = pd.DataFrame(results)

        if not dataset.empty:
            dataset = dataset.sort_values(
                by=[
                    "requires_security_review",
                    "risk_score"
                ],
                ascending=[False, False]
            ).reset_index(drop=True)

            dataset.insert(
                0,
                "risk_rank",
                range(1, len(dataset) + 1)
            )

        return {
            "files_collected": len(files),
            "files_analyzed": len(results),
            "failed_files": len(errors),
            "dataset": dataset,
            "errors": errors
        }