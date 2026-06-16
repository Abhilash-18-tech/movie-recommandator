'''load_data.py
Utility module to load the MovieLens CSV files for the recommendation system.

Usage:
    from src.load_data import load_movies, load_ratings, load_tags, load_links

    movies = load_movies()
    ratings = load_ratings()
    # optional: tags = load_tags()
    # optional: links = load_links()
''' 

import os
import pandas as pd

# Base directory – the project root (one level up from src)
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA_DIR = os.path.join(PROJECT_ROOT, "data")

def _csv_path(filename: str) -> str:
    """Return the absolute path to a CSV file inside the ``data`` directory.

    Parameters
    ----------
    filename: str
        Name of the CSV file (e.g., ``"movies.csv"``).
    """
    path = os.path.join(DATA_DIR, filename)
    if not os.path.exists(path):
        raise FileNotFoundError(f"{filename} not found in {DATA_DIR}")
    return path

def load_movies() -> pd.DataFrame:
    """Load ``movies.csv`` and return a DataFrame with columns ``movieId``, ``title`` and ``genres``.
    """
    return pd.read_csv(_csv_path("movies.csv"))

def load_ratings() -> pd.DataFrame:
    """Load ``ratings.csv`` and return a DataFrame with columns ``userId``, ``movieId``, ``rating`` and ``timestamp``.
    """
    return pd.read_csv(_csv_path("ratings.csv"))

def load_tags() -> pd.DataFrame:
    """Load ``tags.csv`` – optional, returns a DataFrame with ``userId``, ``movieId``, ``tag`` and ``timestamp``.
    """
    return pd.read_csv(_csv_path("tags.csv"))

def load_links() -> pd.DataFrame:
    """Load ``links.csv`` – optional, returns a DataFrame with ``movieId``, ``imdbId`` and ``tmdbId``.
    """
    return pd.read_csv(_csv_path("links.csv"))

# Convenience shortcut: load all core datasets at once
def load_all() -> dict:
    """Return a dictionary with all core DataFrames.

    Example
    -------
    data = load_all()
    movies, ratings = data["movies"], data["ratings"]
    """
    return {
        "movies": load_movies(),
        "ratings": load_ratings(),
        "tags": load_tags(),
        "links": load_links(),
    }
