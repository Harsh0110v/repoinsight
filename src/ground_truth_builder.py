from src.ground_truth_config import (
    PRIORITY_LABEL_MAPPING,
    REPOSITORY_PRIORITY_LABELS
)


class GroundTruthBuilder:

    def extract_priority(self, labels, repository=None):
        if not isinstance(labels, list):
            return "Unlabeled"

        if repository in REPOSITORY_PRIORITY_LABELS:
            mapping = {
                label.lower(): priority
                for label, priority in
                REPOSITORY_PRIORITY_LABELS[repository].items()
            }
        else:
            mapping = PRIORITY_LABEL_MAPPING

        priorities = set()

        for label in labels:
            if not isinstance(label, str):
                continue

            normalized = label.strip().lower()

            if normalized in mapping:
                priorities.add(mapping[normalized])

        if not priorities:
            return "Unlabeled"

        if len(priorities) > 1:
            return "Conflicting"

        return priorities.pop()

    def build_dataset(self, dataframe):
        dataframe = dataframe.copy()

        if dataframe.empty:
            dataframe["ground_truth_priority"] = ""
            return dataframe

        dataframe["ground_truth_priority"] = (
            dataframe.apply(
                lambda issue: self.extract_priority(
                    issue["labels"],
                    repository=(
                        f"{issue['repository_owner']}/"
                        f"{issue['repository']}"
                    ).lower()
                ),
                axis=1
            )
        )

        return dataframe

    def get_labeled_dataset(self, dataframe):
        dataframe = self.build_dataset(dataframe)

        valid_priorities = [
            "Critical",
            "High",
            "Medium",
            "Low"
        ]

        return dataframe[
            dataframe["ground_truth_priority"].isin(
                valid_priorities
            )
        ].reset_index(drop=True)