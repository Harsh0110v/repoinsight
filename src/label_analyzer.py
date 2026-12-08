from collections import Counter


class LabelAnalyzer:

    def count_labels(self, dataframe):
        counter = Counter()

        for labels in dataframe["labels"]:
            if isinstance(labels, list):
                counter.update(labels)

        return dict(counter.most_common())

    def analyze_dataset(self, dataframe):
        total = len(dataframe)

        labeled = dataframe["labels"].apply(
            lambda labels: isinstance(labels, list)
            and len(labels) > 0
        )

        labeled_count = int(labeled.sum())

        return {
            "total_issues": total,
            "labeled_issues": labeled_count,
            "unlabeled_issues": total - labeled_count,
            "label_coverage": (
                round(labeled_count / total * 100, 2)
                if total else 0
            ),
            "unique_labels": len(
                self.count_labels(dataframe)
            )
        }

    def analyze_repositories(self, dataframe):
        results = []

        groups = dataframe.groupby(
            ["repository_owner", "repository"]
        )

        for (owner, repository), issues in groups:
            summary = self.analyze_dataset(issues)

            summary["repository"] = (
                f"{owner}/{repository}"
            )

            results.append(summary)

        return results