from src.data_cleaner import DataCleaner
from src.text_cleaner import TextCleaner
from src.data_normalizer import DataNormalizer
from src.timestamp_processor import TimestampProcessor


class CleaningPipeline:

    def __init__(self):
        self.data_cleaner = DataCleaner()
        self.text_cleaner = TextCleaner()
        self.normalizer = DataNormalizer()
        self.timestamp_processor = TimestampProcessor()

    def run(self, dataframe):
        dataframe = self.data_cleaner.clean_dataset(
            dataframe
        )

        dataframe = self.text_cleaner.clean_dataframe(
            dataframe
        )

        dataframe = self.normalizer.normalize_dataset(
            dataframe
        )

        dataframe = self.timestamp_processor.process_timestamps(
            dataframe
        )

        return dataframe