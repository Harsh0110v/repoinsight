class DuplicateRecommender:

    def recommend_action(self, issue):
        level = issue["duplicate_level"]
        state = issue["matched_issue_state"]

        if level == "Not a Candidate":
            return "No duplicate action required."

        if state == "closed":
            return (
                "Review the closed issue and check "
                "whether its resolution applies."
            )

        if level == "Very Strong Match":
            return (
                "Review both issues for duplication "
                "and consider consolidating them."
            )

        if level == "Strong Match":
            return (
                "Compare issue descriptions and "
                "investigate overlapping problems."
            )

        return (
            "Review the related issue before "
            "starting a separate investigation."
        )

    def generate_explanation(self, issue):
        score = issue["similarity_score"] * 100

        return (
            f"Issue #{issue['issue_number']} and "
            f"issue #{issue['matched_issue_number']} "
            f"have a TF-IDF cosine similarity "
            f"of {score:.2f}%. "
            f"Classification: "
            f"{issue['duplicate_level']}."
        )

    def recommend_dataset(self, dataframe):
        dataframe = dataframe.copy()

        if dataframe.empty:
            dataframe["duplicate_explanation"] = ""
            dataframe["duplicate_recommendation"] = ""
            return dataframe

        dataframe["duplicate_explanation"] = (
            dataframe.apply(
                self.generate_explanation,
                axis=1
            )
        )

        dataframe["duplicate_recommendation"] = (
            dataframe.apply(
                self.recommend_action,
                axis=1
            )
        )

        return dataframe