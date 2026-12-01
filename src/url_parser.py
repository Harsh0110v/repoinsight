import re
from urllib.parse import urlparse


def parse_repository_url(repository_url):
    repository_url = repository_url.strip()

    parsed_url = urlparse(repository_url)

    if parsed_url.scheme not in ("http", "https"):
        raise ValueError("Please enter a valid GitHub URL.")

    if parsed_url.netloc.lower() not in ("github.com", "www.github.com"):
        raise ValueError("Only GitHub repository URLs are supported.")

    path_parts = parsed_url.path.strip("/").split("/")

    if len(path_parts) != 2:
        raise ValueError("Please enter a GitHub repository URL.")

    owner = path_parts[0]
    repository = path_parts[1]

    if repository.endswith(".git"):
        repository = repository[:-4]

    if not re.fullmatch(r"[a-zA-Z0-9-]+", owner):
        raise ValueError("Invalid repository owner.")

    if not re.fullmatch(r"[a-zA-Z0-9_.-]+", repository):
        raise ValueError("Invalid repository name.")

    return owner, repository