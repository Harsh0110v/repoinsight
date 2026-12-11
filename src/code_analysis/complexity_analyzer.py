import tokenize

from radon.complexity import cc_visit
from radon.metrics import mi_visit
from radon.raw import analyze


class ComplexityAnalyzer:

    def analyze_file(self, file_path):
        with tokenize.open(file_path) as file:
            source = file.read()

        blocks = cc_visit(source)

        complexities = [
            block.complexity
            for block in blocks
        ]

        raw_metrics = analyze(source)

        return {
            "lines_of_code": raw_metrics.loc,
            "source_lines": raw_metrics.sloc,
            "function_count": len(blocks),
            "average_complexity": round(
                sum(complexities) / len(complexities), 2
            ) if complexities else 0,
            "maximum_complexity": max(
                complexities, default=0
            ),
            "maintainability_index": round(
                mi_visit(source, multi=True), 2
            )
        }