from sklearn.model_selection import StratifiedGroupKFold

from src.ml_config import (
    RANDOM_STATE,
    TEXT_COLUMN,
    TARGET_COLUMN,
    PRIORITY_CLASSES
)


class DatasetSplitter:

    def split_dataset(self, dataframe):
        dataframe = dataframe.copy()

        if dataframe.empty:
            raise ValueError("Dataset is empty.")

        if dataframe["issue_id"].duplicated().any():
            raise ValueError("Duplicate issue IDs found.")

        if not dataframe[TARGET_COLUMN].isin(
            PRIORITY_CLASSES
        ).all():
            raise ValueError("Invalid priority labels.")

        groups = (
            dataframe[TEXT_COLUMN]
            .str.lower()
            .str.replace(r"\s+", " ", regex=True)
            .str.strip()
        )

        splitter = StratifiedGroupKFold(
            n_splits=5,
            shuffle=True,
            random_state=RANDOM_STATE
        )

        train_indices, test_indices = next(
            splitter.split(
                dataframe,
                dataframe[TARGET_COLUMN],
                groups=groups
            )
        )

        train_dataset = dataframe.iloc[
            train_indices
        ].reset_index(drop=True)

        test_dataset = dataframe.iloc[
            test_indices
        ].reset_index(drop=True)

        for dataset in [train_dataset, test_dataset]:
            if set(dataset[TARGET_COLUMN]) != set(
                PRIORITY_CLASSES
            ):
                raise ValueError(
                    "A priority class is missing "
                    "from the dataset split."
                )

        return train_dataset, test_dataset