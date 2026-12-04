import re


class SeverityFeatures:

    def __init__(self):
        self.critical_keywords = [
            "security vulnerability",
            "data loss",
            "remote code execution",
            "data corruption",
            "production outage",
            "critical",
            "exploit"
        ]

        self.high_keywords = [
            "crash",
            "crashes",
            "memory leak",
            "deadlock",
            "regression",
            "unresponsive",
            "broken",
            "blocker"
        ]

        self.medium_keywords = [
            "error",
            "exception",
            "incorrect",
            "unexpected",
            "failure",
            "timeout",
            "performance"
        ]

    def contains_keyword(self, text, keywords):
        if not isinstance(text, str):
            return False

        return any(
            re.search(
                r"\b" + re.escape(keyword) + r"\b",
                text,
                re.IGNORECASE
            )
            for keyword in keywords
        )

    def calculate_text_severity(self, text):
        if self.contains_keyword(text, self.critical_keywords):
            return 4

        if self.contains_keyword(text, self.high_keywords):
            return 3

        if self.contains_keyword(text, self.medium_keywords):
            return 2

        return 1

    def has_label(self, labels, target_labels):
        if not isinstance(labels, list):
            return 0

        normalized = {
            label.strip().lower()
            for label in labels
            if isinstance(label, str)
        }

        return int(
            bool(normalized.intersection(target_labels))
        )

    def calculate_label_severity(self, labels):
        if self.has_label(
            labels, {"security", "critical", "blocker"}
        ):
            return 4

        if self.has_label(
            labels, {"bug", "regression"}
        ):
            return 3

        if self.has_label(
            labels, {"performance", "enhancement"}
        ):
            return 2

        return 1

    def generate_features(self, dataframe):
        dataframe = dataframe.copy()

        dataframe["text_severity"] = (
            dataframe["combined_text"].apply(
                self.calculate_text_severity
            )
        )

        dataframe["label_severity"] = (
            dataframe["labels"].apply(
                self.calculate_label_severity
            )
        )

        dataframe["is_bug"] = dataframe["labels"].apply(
            lambda labels: self.has_label(
                labels, {"bug", "regression"}
            )
        )

        dataframe["is_security"] = dataframe["labels"].apply(
            lambda labels: self.has_label(
                labels, {"security", "vulnerability"}
            )
        )

        dataframe["is_enhancement"] = dataframe["labels"].apply(
            lambda labels: self.has_label(
                labels, {"enhancement", "feature"}
            )
        )

        dataframe["is_documentation"] = dataframe["labels"].apply(
            lambda labels: self.has_label(
                labels, {"docs", "documentation"}
            )
        )

        dataframe["severity_score"] = dataframe[
            ["text_severity", "label_severity"]
        ].max(axis=1)

        return dataframe