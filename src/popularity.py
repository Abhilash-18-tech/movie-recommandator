import pandas as pd
from src.load_data import load_movies, load_ratings

def get_popular_movies(top_n=10, min_ratings=50):
    """
    Returns a DataFrame of the most popular movies based on a Bayesian average
    or simple average rating with a minimum number of ratings.
    """
    movies = load_movies()
    ratings = load_ratings()
    
    # Calculate stats
    stats = ratings.groupby('movieId').agg(
        avg_rating=('rating', 'mean'),
        num_ratings=('rating', 'count')
    ).reset_index()
    
    # Filter by minimum ratings
    qualified = stats[stats['num_ratings'] >= min_ratings].copy()
    
    if qualified.empty:
        # Fallback if the dataset is too small
        qualified = stats.copy()
        
    # Sort by avg rating and then num ratings
    qualified = qualified.sort_values(by=['avg_rating', 'num_ratings'], ascending=[False, False])
    
    # Get top N
    top_movies = qualified.head(top_n)
    
    # Merge with movie details
    result = top_movies.merge(movies, on='movieId', how='left')
    
    # Add a reason
    result['reason'] = result.apply(lambda x: f"Highly rated ({x['avg_rating']:.1f}★) by {int(x['num_ratings'])} users", axis=1)
    result['score'] = result['avg_rating']
    
    return result[['movieId', 'title', 'genres', 'avg_rating', 'num_ratings', 'score', 'reason']]
