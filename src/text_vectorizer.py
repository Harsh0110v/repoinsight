from sklearn.feature_extraction.text import TfidfVectorizer


class TextVectorizer:

    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            lowercase=True,
            stop_words="english",
            ngram_range=(1, 2),
            max_features=10000,
            sublinear_tf=True
        )

        self.is_fitted = False

    def prepare_texts(self, texts):
        return [
            text if isinstance(text, str) else ""
            for text in texts
        ]

    def fit_transform(self, texts):
        texts = self.prepare_texts(texts)

        if not texts:
            raise ValueError(
                "No issue texts provided."
            )

        self.is_fitted = False

        matrix = self.vectorizer.fit_transform(
            texts
        )

        self.is_fitted = True

        return matrix

    def transform(self, texts):
        if not self.is_fitted:
            raise ValueError(
                "The vectorizer must be fitted first."
            )

        texts = self.prepare_texts(texts)

        return self.vectorizer.transform(texts)

    def get_feature_names(self):
        if not self.is_fitted:
            raise ValueError(
                "The vectorizer must be fitted first."
            )

        return self.vectorizer.get_feature_names_out()