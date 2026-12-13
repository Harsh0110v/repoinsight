import pandas as pd


class ContributorProcessor:
    COLUMNS = [
        "developer_id", "username", "contributions",
        "profile_url", "avatar_url"
    ]

    def process_contributor(self, contributor):
        return {
            "developer_id": contributor["id"],
            "username": contributor["login"],
            "contributions": contributor.get("contributions", 0),
            "profile_url": contributor.get("html_url", ""),
            "avatar_url": contributor.get("avatar_url", "")
        }

    def process_contributors(self, contributors):
        records = [self.process_contributor(item) for item in contributors]
        dataset = pd.DataFrame(records, columns=self.COLUMNS)

        if dataset.empty:
            return dataset

        return dataset.drop_duplicates(subset=["developer_id"]).sort_values(
            by="contributions", ascending=False
        ).reset_index(drop=True)