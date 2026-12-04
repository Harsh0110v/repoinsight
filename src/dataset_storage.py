from pathlib import Path
import json
import re

import pandas as pd


class DatasetStorage:

    def __init__(self, base_directory="data/raw"):
        self.base_directory = Path(base_directory)

        self.base_directory.mkdir(
            parents=True,
            exist_ok=True
        )

    def generate_filename(self, owner, repository, extension):
        if extension not in ("csv", "json"):
            raise ValueError("Unsupported file format.")

        filename = f"{owner}_{repository}"

        filename = re.sub(
            r"[^a-zA-Z0-9_.-]",
            "_",
            filename
        )

        return f"{filename}_issues.{extension}"

    def get_file_path(self, owner, repository, extension):
        filename = self.generate_filename(
            owner,
            repository,
            extension
        )

        return self.base_directory / filename

    def save_csv(self, dataframe, owner, repository):
        file_path = self.get_file_path(
            owner,
            repository,
            "csv"
        )

        export_data = dataframe.copy()

        if "labels" in export_data.columns:
            export_data["labels"] = export_data["labels"].apply(
                lambda labels: json.dumps(
                    labels,
                    ensure_ascii=False
                )
            )

        export_data.to_csv(
            file_path,
            index=False,
            encoding="utf-8"
        )

        return file_path

    def save_json(self, dataframe, owner, repository):
        file_path = self.get_file_path(
            owner,
            repository,
            "json"
        )

        dataframe.to_json(
            file_path,
            orient="records",
            indent=4,
            force_ascii=False
        )

        return file_path

    def load_csv(self, owner, repository):
        file_path = self.get_file_path(
            owner,
            repository,
            "csv"
        )

        if not file_path.exists():
            raise FileNotFoundError(
                f"Dataset not found: {file_path}"
            )

        dataframe = pd.read_csv(
            file_path,
            encoding="utf-8",
            keep_default_na=False
        )

        if "labels" in dataframe.columns:
            dataframe["labels"] = dataframe["labels"].apply(
                json.loads
            )

        return dataframe

    def load_json(self, owner, repository):
        file_path = self.get_file_path(
            owner,
            repository,
            "json"
        )

        if not file_path.exists():
            raise FileNotFoundError(
                f"Dataset not found: {file_path}"
            )

        with file_path.open("r", encoding="utf-8") as file:
            records = json.load(file)

        return pd.DataFrame(records)