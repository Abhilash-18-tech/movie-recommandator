import os
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .load_data import load_movies, load_tags

# ---------------------------------------------------------------------------
# Data preparation utilities
# ---------------------------------------------------------------------------

def _combine_features(movies: pd.DataFrame, tags: pd.DataFrame) -> pd.DataFrame:
    """Return a DataFrame with one row per movie and a combined textual
    representation.

    The combined text consists of the ``genres`` column and all tag strings
    associated with the movie (joined by spaces).  Any missing values are
    treated as empty strings.
    """
    # Ensure expected columns exist
    movies = movies.copy()
    movies["genres"] = movies["genres"].fillna("")

    # Aggregate tags per movieId into a single space‑separated string
    tags_agg = (
        tags.groupby("movieId")["tag"]
        .apply(lambda s: " ".join(s.astype(str)))
        .reset_index()
        .rename(columns={"tag": "tags_text"})
    )
    tags_agg["tags_text"] = tags_agg["tags_text"].fillna("")

    # Merge with movies
    df = movies.merge(tags_agg, on="movieId", how="left")
    df["tags_text"] = df["tags_text"].fillna("")

    # Build combined textual field
    df["combined"] = (df["genres"] + " " + df["tags_text"]).str.strip()
    return df[["movieId", "title", "combined"]]

# ---------------------------------------------------------------------------
# Model construction
# ---------------------------------------------------------------------------

class ContentBasedRecommender:
    """Simple content‑based recommender using TF‑IDF over genres + tags.

    Example
    -------
    >>> recommender = ContentBasedRecommender()
    >>> recommender.fit()
    >>> recommender.recommend("Toy Story (1995)", top_n=5)
    """

    def __init__(self):
        self.movies_df = None  # DataFrame with movieId, title, combined
        self.tfidf_matrix = None
        self.similarity_matrix = None
        self.vectorizer = TfidfVectorizer(stop_words="english")

    def fit(self):
        """Load data, build TF‑IDF matrix and compute pairwise cosine similarity.
        """
        movies = load_movies()
        tags = load_tags()
        self.movies_df = _combine_features(movies, tags)
        # TF‑IDF over the combined textual field
        self.tfidf_matrix = self.vectorizer.fit_transform(self.movies_df["combined"])
        # Cosine similarity – dense matrix can be large; keep as sparse if needed
        self.similarity_matrix = cosine_similarity(self.tfidf_matrix, dense_output=False)
        return self

    def _get_movie_index(self, title: str) -> int:
        """Return the integer index of the movie with the given title.
        Raises ``ValueError`` if not found.
        """
        matches = self.movies_df[self.movies_df["title"].str.lower() == title.lower()]
        if matches.empty:
            raise ValueError(f"Movie title '{title}' not found in dataset.")
        return matches.index[0]

    def recommend(self, title: str, top_n: int = 10) -> pd.DataFrame:
        """Return a DataFrame of the *top_n* most similar movies to ``title``.

        The returned DataFrame contains ``movieId``, ``title`` and ``similarity``
        columns sorted by descending similarity (the query movie itself is
        excluded).
        """
        idx = self._get_movie_index(title)
        # Retrieve similarity scores for the target movie (as a sparse row)
        sim_scores = self.similarity_matrix[idx]
        # Convert to (index, score) pairs, drop the query movie itself
        sim_scores = pd.Series(sim_scores.toarray().ravel(), index=self.movies_df.index)
        sim_scores = sim_scores.drop(idx).nlargest(top_n)
        result = self.movies_df.loc[sim_scores.index, ["movieId", "title"]].copy()
        result["similarity"] = sim_scores.values
        return result.reset_index(drop=True)

# ---------------------------------------------------------------------------
# Helper function for quick usage without instantiating the class
# ---------------------------------------------------------------------------

def recommend(title: str, top_n: int = 10) -> pd.DataFrame:
    """Convenient one‑off recommendation function.

    The function lazily creates a singleton ``ContentBasedRecommender`` instance
    that is reused across calls within the same interpreter session.
    """
    if not hasattr(recommend, "_recommender"):
        recommend._recommender = ContentBasedRecommender().fit()
    return recommend._recommender.recommend(title, top_n)
