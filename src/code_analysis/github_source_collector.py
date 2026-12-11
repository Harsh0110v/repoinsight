import base64
import binascii

from pathlib import Path, PurePosixPath

from src.github_client import GitHubClient, GitHubAPIError
from src.url_parser import parse_repository_url

from src.code_analysis.config import (
    MAX_SOURCE_FILES,
    MAX_FILE_SIZE_BYTES,
    SUPPORTED_EXTENSIONS,
    EXCLUDED_DIRECTORIES
)


class GitHubSourceCollector:

    def __init__(self):
        self.client = GitHubClient()

    def is_supported(self, item):
        path = PurePosixPath(item["path"])

        if item.get("type") != "blob":
            return False

        if item.get("mode") not in ("100644", "100755"):
            return False

        if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            return False

        if any(
            part in EXCLUDED_DIRECTORIES
            for part in path.parts
        ):
            return False

        if item.get("size", 0) > MAX_FILE_SIZE_BYTES:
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

        branch = metadata["default_branch"]

        tree = self.client.get(
            f"/repos/{owner}/{repository}/git/trees/{branch}",
            params={"recursive": "1"}
        )

        candidates = [
            item
            for item in tree.get("tree", [])
            if self.is_supported(item)
        ]

        candidates.sort(key=lambda item: item["path"])

        root = Path(destination).resolve()
        root.mkdir(parents=True, exist_ok=True)

        downloaded = []
        errors = []

        for item in candidates[:MAX_SOURCE_FILES]:
            try:
                relative_path = PurePosixPath(item["path"])

                target = root.joinpath(
                    *relative_path.parts
                ).resolve()

                if not target.is_relative_to(root):
                    raise ValueError("Unsafe file path.")

                blob = self.client.get(
                    f"/repos/{owner}/{repository}"
                    f"/git/blobs/{item['sha']}"
                )

                if blob.get("encoding") != "base64":
                    raise ValueError("Unsupported encoding.")

                content = base64.b64decode(blob["content"])

                if len(content) > MAX_FILE_SIZE_BYTES:
                    raise ValueError("File exceeds size limit.")

                target.parent.mkdir(
                    parents=True,
                    exist_ok=True
                )

                target.write_bytes(content)

                downloaded.append(item["path"])

            except GitHubAPIError:
                raise

            except (
                OSError,
                ValueError,
                KeyError,
                binascii.Error
            ) as error:

                errors.append({
                    "file": item["path"],
                    "error": str(error)
                })

        return {
            "repository": f"{owner}/{repository}",
            "branch": branch,
            "available_files": len(candidates),
            "downloaded_files": len(downloaded),
            "tree_truncated": tree.get("truncated", False),
            "errors": errors
        }