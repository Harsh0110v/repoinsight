from src.issue_collector import IssueCollector
from src.issue_processor import IssueProcessor
from src.url_parser import parse_repository_url
from src.github_client import GitHubAPIError


def main():
    repository_url = input("Enter GitHub repository URL: ")

    try:
        owner, repository = parse_repository_url(repository_url)

        collector = IssueCollector()
        processor = IssueProcessor()

        issues = collector.collect_issues(
            owner,
            repository,
            max_pages=2
        )

        processed_issues = processor.process_issues(issues)

        print("\nRepository:", f"{owner}/{repository}")
        print("Issues collected:", len(issues))
        print("Issues processed:", len(processed_issues))

        if processed_issues:
            print("\nSample issue")
            print("-" * 40)

            sample = processed_issues[0]

            for key, value in sample.items():
                if key == "body":
                    value = value[:200]

                print(f"{key}: {value}")

            print("\nAttributes collected:", len(sample))

        else:
            print("No issues found.")

    except (ValueError, GitHubAPIError) as error:
        print(f"Error: {error}")


if __name__ == "__main__":
    main()