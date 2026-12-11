import numpy as np

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.text_cleaner import TextCleaner


class ExpertiseMatcher:

    def __init__(self):
        self.cleaner = TextCleaner()

    def match(self, issue_title, issue_body, profiles):

        dataset = profiles.copy()

        if dataset.empty:
            dataset["expertise_similarity"] = []
            return dataset

        issue_text = self.cleaner.clean_text(
            f"{issue_title or ''} {issue_body or ''}"
        )

        documents = (
            dataset["expertise_text"]
            .fillna("")
            .tolist()
        )

        vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            max_features=10000,
            sublinear_tf=True
        )

        try:
            profile_vectors = vectorizer.fit_transform(
                documents
            )

            issue_vector = vectorizer.transform(
                [issue_text]
            )

            similarities = cosine_similarity(
                issue_vector,
                profile_vectors
            ).flatten()

        except ValueError as error:

            if "empty vocabulary" not in str(error):
                raise

            similarities = np.zeros(len(dataset))

        dataset["expertise_similarity"] = np.clip(
            similarities,
            0,
            1
        )

        return dataset