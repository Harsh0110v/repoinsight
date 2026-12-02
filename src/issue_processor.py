class IssueProcessor:

    def process_issue(self, issue):
        user = issue.get("user") or {}
        reactions = issue.get("reactions") or {}

        labels = [
            label["name"]
            for label in issue.get("labels", [])
        ]

        return {
            "issue_id": issue.get("id"),
            "issue_number": issue.get("number"),
            "title": issue.get("title"),
            "body": issue.get("body") or "",
            "state": issue.get("state"),
            "author": user.get("login"),
            "created_at": issue.get("created_at"),
            "updated_at": issue.get("updated_at"),
            "closed_at": issue.get("closed_at"),
            "comments_count": issue.get("comments", 0),
            "reactions_count": reactions.get("total_count", 0),
            "labels": labels,
            "labels_count": len(labels),
            "assignees_count": len(issue.get("assignees", [])),
            "author_association": issue.get("author_association"),
            "locked": issue.get("locked", False),
            "url": issue.get("html_url")
        }

    def process_issues(self, issues):
        return [
            self.process_issue(issue)
            for issue in issues
        ]