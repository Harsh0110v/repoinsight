from src.severity_features import SeverityFeatures


class KeywordBaseline:

    def __init__(self):
        self.severity = SeverityFeatures()

        self.priority_mapping = {
            1: "Low",
            2: "Medium",
            3: "High",
            4: "Critical"
        }

    def predict_issue(self, text):
        if not isinstance(text, str):
            text = ""

        score = self.severity.calculate_text_severity(
            text
        )

        return self.priority_mapping[score]

    def predict(self, texts):
        return [
            self.predict_issue(text)
            for text in texts
        ]