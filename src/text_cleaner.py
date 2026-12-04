import re
import html


class TextCleaner:

    def clean_text(self, text):
        if not isinstance(text, str):
            return ""

        text = html.unescape(text)

        text = re.sub(
            r"<!--.*?-->",
            " ",
            text,
            flags=re.DOTALL
        )

        text = re.sub(
            r"https?://\S+",
            " ",
            text
        )

        text = re.sub(
            r"!\[([^\]]*)\]\([^)]+\)",
            r"\1",
            text
        )

        text = re.sub(
            r"\[([^\]]+)\]\([^)]+\)",
            r"\1",
            text
        )

        text = re.sub(
            r"\s+",
            " ",
            text
        )

        return text.strip()

    def clean_dataframe(self, dataframe):
        dataframe = dataframe.copy()

        dataframe["clean_title"] = (
            dataframe["title"].apply(self.clean_text)
        )

        dataframe["clean_body"] = (
            dataframe["body"].apply(self.clean_text)
        )

        dataframe["combined_text"] = (
            dataframe["clean_title"]
            + " "
            + dataframe["clean_body"]
        ).str.strip()

        return dataframe