from pprint import pprint

from src.code_analysis.complexity_analyzer import (
    ComplexityAnalyzer
)
from src.code_analysis.security_analyzer import (
    SecurityAnalyzer
)
from src.code_analysis.quality_analyzer import (
    QualityAnalyzer
)


def main():
    file_path = "src/github_client.py"

    analyzers = {
        "Complexity Analysis": ComplexityAnalyzer(),
        "Security Analysis": SecurityAnalyzer(),
        "Quality Analysis": QualityAnalyzer()
    }

    print(f"\nAnalyzing: {file_path}")

    for name, analyzer in analyzers.items():
        print(f"\n{name}")
        print("=" * 60)

        result = analyzer.analyze_file(file_path)

        pprint(result)


if __name__ == "__main__":
    main()