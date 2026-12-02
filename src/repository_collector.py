import pandas as pd

from src.dataset_builder import DatasetBuilder
from src.dataset_storage import DatasetStorage
from src.url_parser import parse_repository_url
from src.github_client import GitHubAPIError


class RepositoryCollector:

    def __init__(self):
        self.builder = DatasetBuilder()
        self.storage = DatasetStorage()

    def collect_repositories(
        self,
        repository_urls,
        state="all",
        max_pages=5
    ):
        datasets = []
        results = []
        visited = set()

        for repository_url in repository_urls:

            try:
                owner, repository = parse_repository_url(
                    repository_url
                )

                repository_name = f"{owner}/{repository}"

                if repository_name.lower() in visited:
                    continue

                visited.add(repository_name.lower())

                dataframe = self.builder.build_dataset(
                    owner,
                    repository,
                    state=state,
                    max_pages=max_pages
                )

                if dataframe.empty:
                    results.append({
                        "repository": repository_name,
                        "status": "empty",
                        "issues": 0
                    })

                    continue

                self.storage.save_csv(
                    dataframe,
                    owner,
                    repository
                )

                self.storage.save_json(
                    dataframe,
                    owner,
                    repository
                )

                datasets.append(dataframe)

                results.append({
                    "repository": repository_name,
                    "status": "success",
                    "issues": len(dataframe)
                })

            except (ValueError, GitHubAPIError, OSError) as error:
                results.append({
                    "repository": repository_url,
                    "status": "failed",
                    "issues": 0,
                    "error": str(error)
                })

        if datasets:
            combined_dataset = pd.concat(
                datasets,
                ignore_index=True
            )

            combined_dataset = combined_dataset.drop_duplicates(
                subset=["issue_id"]
            ).reset_index(drop=True)

        else:
            combined_dataset = pd.DataFrame(
                columns=[
                    "repository_owner",
                    "repository",
                    *self.builder.columns
                ]
            )

        return combined_dataset, results    