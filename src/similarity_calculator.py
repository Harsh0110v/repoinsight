import numpy as np

from sklearn.metrics.pairwise import cosine_similarity


class SimilarityCalculator:

    def calculate_matrix(self, vectors):
        if vectors.shape[0] == 0:
            raise ValueError(
                "No vectors provided."
            )

        similarity_matrix = cosine_similarity(
            vectors
        )

        return np.clip(
            similarity_matrix,
            0,
            1
        )

    def calculate_similarity(
        self,
        first_vector,
        second_vector
    ):
        similarity = cosine_similarity(
            first_vector,
            second_vector
        )

        return float(
            np.clip(similarity[0, 0], 0, 1)
        )