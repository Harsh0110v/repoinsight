class RiskClassifier:

    def classify(self, score):
        if not 0 <= score <= 100:
            raise ValueError("Invalid risk score.")

        if score >= 75:
            return "Critical"

        if score >= 50:
            return "High"

        if score >= 25:
            return "Medium"

        return "Low"