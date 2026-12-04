import re


class TextFeatures:

    def count_words(self, text):
        if not isinstance(text, str):
            return 0

        return len(text.split())

    def count_code_blocks(self, text):
        if not isinstance(text, str):
            return 0

        return len(
            re.findall(r"```.*?```", text, flags=re.DOTALL)
        )

    def contains_error_message(self, text):
        if not isinstance(text, str):
            return 0

        pattern = (
            r"\b(error|exception|traceback|"
            r"crash|failed|failure)\b"
        )

        return int(
            bool(re.search(pattern, text, re.IGNORECASE))
        )

    def generate_features(self, dataframe):
        dataframe = dataframe.copy()

        dataframe["title_word_count"] = (
            dataframe["clean_title"].apply(self.count_words)
        )

        dataframe["body_word_count"] = (
            dataframe["clean_body"].apply(self.count_words)
        )

        dataframe["total_word_count"] = (
            dataframe["combined_text"].apply(self.count_words)
        )

        dataframe["code_block_count"] = (
            dataframe["body"].apply(self.count_code_blocks)
        )

        dataframe["contains_error"] = (
            dataframe["combined_text"].apply(
                self.contains_error_message
            )
        )

        dataframe["has_description"] = (
            dataframe["body_word_count"] > 0
        ).astype(int)

        return dataframe