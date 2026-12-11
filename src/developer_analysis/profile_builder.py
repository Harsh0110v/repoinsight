from collections import Counter

import pandas as pd

from src.developer_analysis.config import (
    ACTIVITY_WINDOW_DAYS
)


class ProfileBuilder:

    def build_profiles(
        self,
        contributors,
        participation,
        reference_time=None
    ):

        if reference_time is None:
            reference_time = pd.Timestamp.now(tz="UTC")

        else:
            reference_time = pd.to_datetime(
                reference_time,
                utc=True
            )

        cutoff = reference_time - pd.Timedelta(
            days=ACTIVITY_WINDOW_DAYS
        )

        profiles = []

        for _, contributor in contributors.iterrows():

            username = contributor["username"]

            history = participation[
                participation["username"]
                == username.lower()
            ]

            history = history[
                history["closed_at"].notna()
                & (history["closed_at"] <= reference_time)
            ]

            labels = Counter(
                label
                for issue_labels in history["labels"]
                for label in issue_labels
            )

            recent = history[
                history["closed_at"] >= cutoff
            ]

            latest_activity = (
                history["closed_at"].max()
                if not history.empty
                else pd.NaT
            )

            profiles.append({
                "developer_id": contributor["developer_id"],
                "username": username,
                "profile_url": contributor["profile_url"],
                "contributions": contributor["contributions"],
                "historical_issues": len(history),
                "authored_issues": int(
                    history["is_author"].sum()
                ),
                "assigned_issues": int(
                    history["is_assignee"].sum()
                ),
                "commented_issues": int(
                    history["is_commenter"].sum()
                ),
                "recent_issues": len(recent),
                "latest_issue_closed_at": latest_activity,
                "expertise_labels": [
                    label
                    for label, count in labels.most_common(10)
                ],
                "expertise_text": " ".join(
                    history["combined_text"].tolist()
                )
            })

        return pd.DataFrame(profiles)   