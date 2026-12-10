from src.calibrated_config import CALIBRATED_FEATURES


ABLATION_EXPERIMENTS = {
    "All Factors": CALIBRATED_FEATURES.copy()
}

for feature in CALIBRATED_FEATURES:
    name = feature.replace(
        "normalized_", ""
    ).capitalize()

    ABLATION_EXPERIMENTS[f"Without {name}"] = [
        item for item in CALIBRATED_FEATURES
        if item != feature
    ]

ABLATION_EXPERIMENTS["Repository Only"] = [
    "normalized_repository"
]

ABLATION_EXPERIMENTS["Severity Only"] = [
    "normalized_severity"
]