import requests

from src.config import GITHUB_TOKEN, GITHUB_API_URL, REQUEST_TIMEOUT


class GitHubAPIError(Exception):
    pass


class GitHubClient:
    def __init__(self):
        self.base_url = GITHUB_API_URL
        self.headers = {"Accept": "application/vnd.github+json"}

        if GITHUB_TOKEN:
            self.headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"

    def get(self, endpoint, params=None):
        url = f"{self.base_url}/{endpoint.lstrip('/')}"

        try:
            response = requests.get(
                url, headers=self.headers, params=params,
                timeout=REQUEST_TIMEOUT
            )
        except requests.exceptions.Timeout:
            raise GitHubAPIError("The GitHub API request timed out.")
        except requests.exceptions.ConnectionError:
            raise GitHubAPIError("Unable to connect to GitHub.")
        except requests.exceptions.RequestException as error:
            raise GitHubAPIError(f"GitHub request failed: {error}")

        status = response.status_code
        retry_after = response.headers.get("Retry-After")
        remaining = response.headers.get("X-RateLimit-Remaining")

        if status == 404:
            raise GitHubAPIError("Repository or requested resource not found.")

        if status == 401:
            raise GitHubAPIError("GitHub authentication failed.")

        if status == 429 or (status == 403 and (remaining == "0" or retry_after)):
            message = "GitHub API rate limit reached. Try again later."
            if retry_after:
                message += f" Retry after {retry_after} seconds."
            raise GitHubAPIError(message)

        if status == 403:
            raise GitHubAPIError("GitHub denied access to the requested resource.")

        if status != 200:
            raise GitHubAPIError(f"GitHub API returned status {status}.")

        try:
            return response.json()
        except ValueError:
            raise GitHubAPIError("GitHub returned an invalid response.")

    def get_repository(self, owner, repository):
        return self.get(f"repos/{owner}/{repository}")

    def get_paginated(self, endpoint, params=None, max_pages=5):
        if max_pages < 1:
            raise ValueError("Maximum pages must be at least 1.")

        results = []
        request_params = dict(params or {})
        request_params["per_page"] = 100

        for page in range(1, max_pages + 1):
            request_params["page"] = page
            page_data = self.get(endpoint, params=request_params)

            if not isinstance(page_data, list):
                raise GitHubAPIError("Expected a list from the GitHub API.")

            results.extend(page_data)

            if len(page_data) < request_params["per_page"]:
                break

        return results

    def get_rate_limit(self):
        return self.get("rate_limit")["resources"]["core"]