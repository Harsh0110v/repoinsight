from pathlib import Path

from src.code_analysis.config import (
    SUPPORTED_EXTENSIONS,
    MAX_SOURCE_FILES,
    MAX_FILE_SIZE_BYTES,
    EXCLUDED_DIRECTORIES
)


class FileCollector:

    def collect_files(self, directory):
        root = Path(directory).resolve()

        if not root.is_dir():
            raise ValueError("Invalid source directory.")

        files = []

        for path in sorted(root.rglob("*")):

            if path.is_symlink() or not path.is_file():
                continue

            relative_path = path.relative_to(root)

            if any(
                part in EXCLUDED_DIRECTORIES
                for part in relative_path.parts
            ):
                continue

            if not path.resolve().is_relative_to(root):
                continue

            if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
                continue

            size = path.stat().st_size

            if size > MAX_FILE_SIZE_BYTES:
                continue

            files.append({
                "file_path": str(path),
                "relative_path": relative_path.as_posix(),
                "file_name": path.name,
                "size_bytes": size
            })

            if len(files) >= MAX_SOURCE_FILES:
                break

        return files