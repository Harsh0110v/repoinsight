import base64
import binascii

from pathlib import Path, PurePosixPath
from urllib.parse import quote

from src.github_client import GitHubClient, GitHubAPIError
from src.url_parser import parse_repository_url

from src.code_analysis.config import (
    SUPPORTED_EXTENSIONS,
    MAX_SOURCE_FILES,
    MAX_FILE_SIZE_BYTES,
    EXCLUDED_DIRECTORIES
)

from src.code_analysis.path_validator import PathValidator


class GitHubSourceCollector:

    def __init__(self):

        self.client = GitHubClient()

    def is_supported(self, item):

        raw_path = item.get("path", "")

        if not PathValidator.is_safe(raw_path):
            return False

        path = PurePosixPath(raw_path)

        if item.get("type") != "blob":
            return False

        if item.get("mode") not in {"100644", "100755"}:
            return False

        if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            return False

        if any(
            part.lower() in EXCLUDED_DIRECTORIES
            for part in path.parts[:-1]
        ):
            return False

        size = item.get("size", 0)

        if not isinstance(size, int):
            return False

        if size < 0 or size > MAX_FILE_SIZE_BYTES:
            return False

        return True

    def collect(self, repository_url, destination):

        owner, repository = parse_repository_url(
            repository_url
        )

        metadata = self.client.get_repository(
            owner,
            repository
        )

        branch = metadata.get("default_branch", "main")

        encoded_branch = quote(branch, safe="")

        tree_response = self.client.get(
            f"/repos/{owner}/{repository}/git/trees/"
            f"{encoded_branch}",
            params={"recursive": "1"}
        )

        candidates = sorted(
            [
                item
                for item in tree_response.get("tree", [])
                if self.is_supported(item)
            ],
            key=lambda item: item["path"]
        )

        root = Path(destination).resolve()
        root.mkdir(parents=True, exist_ok=True)

        downloaded_files = 0
        errors = []
        downloaded_paths = set()

        for item in candidates[:MAX_SOURCE_FILES]:

            relative_path = item["path"]

            try:

                target = (root / relative_path).resolve()

                if not target.is_relative_to(root):

                    raise ValueError(
                        "Unsafe destination path."
                    )

                normalized_path = relative_path.casefold()

                if normalized_path in downloaded_paths:

                    raise ValueError(
                        "Duplicate destination path."
                    )

                blob = self.client.get(
                    f"/repos/{owner}/{repository}/"
                    f"git/blobs/{item['sha']}"
                )

                if blob.get("encoding") != "base64":

                    raise ValueError(
                        "Unsupported blob encoding."
                    )

                encoded_content = (
                    blob["content"]
                    .replace("\n", "")
                    .replace("\r", "")
                )

                content = base64.b64decode(
                    encoded_content,
                    validate=True
                )

                if len(content) > MAX_FILE_SIZE_BYTES:

                    raise ValueError(
                        "Source file exceeds size limit."
                    )

                target.parent.mkdir(
                    parents=True,
                    exist_ok=True
                )

                target.write_bytes(content)

                downloaded_paths.add(normalized_path)

                downloaded_files += 1

            except GitHubAPIError:

                raise

            except (
                OSError,
                ValueError,
                KeyError,
                TypeError,
                AttributeError,
                binascii.Error
            ) as error:

                errors.append({
                    "file": relative_path,
                    "error": str(error)
                })

        return {
            "repository": f"{owner}/{repository}",
            "branch": branch,
            "available_files": len(candidates),
            "downloaded_files": downloaded_files,
            "tree_truncated": tree_response.get(
                "truncated",
                False
            ),
            "errors": errors
        }