from src.github_client import GitHubClient, GitHubAPIError
from src.url_parser import parse_repository_url


def main():
    repository_url = input("Enter GitHub repository URL: ")

    try:
        owner, repository = parse_repository_url(repository_url)

        client = GitHubClient()

        repository_data = client.get_repository(
            owner,
            repository
        )

        print("\nRepository Information")
        print("-" * 40)

        print("Name:", repository_data["full_name"])
        print("Description:", repository_data["description"])
        print("Language:", repository_data["language"])
        print("Stars:", repository_data["stargazers_count"])
        print("Forks:", repository_data["forks_count"])
        print("Open issues and PRs:", repository_data["open_issues_count"])

    except (ValueError, GitHubAPIError) as error:
        print(f"\nError: {error}")


if __name__ == "__main__":
    main()