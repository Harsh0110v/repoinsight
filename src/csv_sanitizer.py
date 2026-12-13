class CSVSanitizer:

    FORMULA_PREFIXES = ("=", "+", "-", "@")

    @classmethod
    def sanitize_value(cls, value):

        if not isinstance(value, str):
            return value

        stripped = value.lstrip()

        if (
            stripped.startswith(cls.FORMULA_PREFIXES)
            or value.startswith(("\t", "\r", "\n"))
        ):
            return "'" + value

        return value

    @classmethod
    def sanitize_dataframe(cls, dataframe):

        dataset = dataframe.copy()

        for column in dataset.columns:

            dataset[column] = dataset[column].map(
                cls.sanitize_value
            )

        return dataset

    @classmethod
    def to_csv(cls, dataframe):

        dataset = cls.sanitize_dataframe(dataframe)

        return dataset.to_csv(
            index=False
        ).encode("utf-8-sig")