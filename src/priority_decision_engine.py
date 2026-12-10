from src.severity_features import SeverityFeatures


class PriorityDecisionEngine:

    PRIORITY_VALUES = {
        "Low": 1,
        "Medium": 2,
        "High": 3,
        "Critical": 4
    }

    SEVERITY_PRIORITIES = {
        1: "Low",
        2: "Medium",
        3: "High",
        4: "Critical"
    }

    ADDITIONAL_CRITICAL_KEYWORDS = [
        "production service unavailable",
        "production server unavailable",
        "permanently deleted",
        "unauthorized access",
        "unauthenticated users can access",
        "sensitive information exposed"
    ]

    def __init__(self):
        self.severity_features = SeverityFeatures()

    def detect_severity(self, text):
        severity = (
            self.severity_features.calculate_text_severity(
                text
            )
        )

        normalized_text = text.lower()

        for keyword in self.ADDITIONAL_CRITICAL_KEYWORDS:
            if keyword in normalized_text:
                severity = 4
                break

        return severity

    def recommend(self, text, predicted_priority):
        if predicted_priority not in self.PRIORITY_VALUES:
            raise ValueError("Invalid predicted priority.")

        severity = self.detect_severity(text)

        detected_priority = self.SEVERITY_PRIORITIES[
            severity
        ]

        predicted_value = self.PRIORITY_VALUES[
            predicted_priority
        ]

        recommended_value = max(
            predicted_value,
            severity
        )

        recommended_priority = self.SEVERITY_PRIORITIES[
            recommended_value
        ]

        adjusted = recommended_value > predicted_value

        requires_review = recommended_value == 4

        if adjusted:
            explanation = (
                f"The ML model predicted {predicted_priority}, "
                f"but textual risk indicators suggest "
                f"{detected_priority} severity. "
                f"The provisional recommendation is "
                f"{recommended_priority}."
            )

        else:
            explanation = (
                f"The provisional recommendation retains "
                f"the ML prediction of {predicted_priority}."
            )

        if requires_review:
            action = (
                "Request immediate manual review and "
                "verify the reported impact."
            )

        elif recommended_priority == "High":
            action = (
                "Prioritize investigation and verify "
                "the affected functionality."
            )

        elif recommended_priority == "Medium":
            action = (
                "Review and schedule investigation "
                "during an upcoming development cycle."
            )

        else:
            action = (
                "Monitor during routine issue triage."
            )

        return {
            "predicted_priority": predicted_priority,
            "detected_severity": detected_priority,
            "recommended_priority": recommended_priority,
            "priority_adjusted": adjusted,
            "requires_manual_review": requires_review,
            "decision_explanation": explanation,
            "recommended_action": action
        }