import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from src.load_data import load_movies, load_ratings
import sqlite3
import os

DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "movie_app.db"))

def get_combined_ratings():
    """
    Combines the static ratings from the CSV with the live ratings from the SQLite database.
    """
    # 1. Load static ratings
    csv_ratings = load_ratings()
    
    # 2. Load DB ratings
    try:
        conn = sqlite3.connect(DB_PATH)
        db_ratings = pd.read_sql_query("SELECT user_id as userId, movie_id as movieId, rating FROM user_ratings", conn)
        conn.close()
        
        # We need to ensure DB user IDs don't overlap with static ones
        # Static user IDs usually go up to 600 or so. Let's offset DB user IDs by 10000.
        if not db_ratings.empty:
            db_ratings['userId'] = db_ratings['userId'] + 100000
            
            # Combine them
            combined = pd.concat([csv_ratings[['userId', 'movieId', 'rating']], db_ratings], ignore_index=True)
            return combined
    except Exception as e:
        print(f"Error loading DB ratings: {e}")
        pass
        
    return csv_ratings[['userId', 'movieId', 'rating']]


def build_user_item_matrix():
    """Builds and returns the user-item matrix."""
    ratings = get_combined_ratings()
    matrix = ratings.pivot_table(index='userId', columns='movieId', values='rating')
    matrix.fillna(0, inplace=True)
    return matrix


def get_user_recommendations(user_id, top_n=10):
    """
    Provides user-based collaborative filtering recommendations.
    user_id is the database user_id, so we add 100000 to match the combined matrix.
    """
    matrix = build_user_item_matrix()
    movies = load_movies()
    
    target_user = user_id + 100000
    
    if target_user not in matrix.index:
        # Fallback if user has no ratings
        from src.popularity import get_popular_movies
        return get_popular_movies(top_n=top_n)
        
    # Compute similarity for this user against all others
    # matrix is users x movies
    target_vector = matrix.loc[target_user].values.reshape(1, -1)
    
    # Cosine similarity between target user and all users
    sims = cosine_similarity(target_vector, matrix.values).flatten()
    user_similarity = pd.Series(sims, index=matrix.index)
    
    # Get top 20 similar users
    similar_users = user_similarity.sort_values(ascending=False).drop(target_user, errors='ignore').head(20)
    
    # Movies already watched
    watched_movies = matrix.columns[matrix.loc[target_user] > 0].tolist()
    
    movie_scores = {}
    
    for sim_user, sim_score in similar_users.items():
        if sim_score <= 0: continue
            
        user_ratings = matrix.loc[sim_user]
        # Only movies the target user hasn't watched
        unwatched = user_ratings[(user_ratings > 0) & (~user_ratings.index.isin(watched_movies))]
        
        for movie_id, rating in unwatched.items():
            if movie_id not in movie_scores:
                movie_scores[movie_id] = {'score': 0, 'weight': 0}
            movie_scores[movie_id]['score'] += sim_score * rating
            movie_scores[movie_id]['weight'] += sim_score
            
    recommendations = []
    for movie_id, data in movie_scores.items():
        if data['weight'] > 0:
            pred_rating = data['score'] / data['weight']
            recommendations.append({'movieId': movie_id, 'score': pred_rating})
            
    rec_df = pd.DataFrame(recommendations)
    if rec_df.empty:
        from src.popularity import get_popular_movies
        return get_popular_movies(top_n=top_n)
        
    rec_df = rec_df.sort_values('score', ascending=False).head(top_n)
    
    # Merge with movie info
    result = rec_df.merge(movies, on='movieId', how='left')
    result['reason'] = "Because users similar to you liked this"
    
    # Add average rating for display
    ratings_stats = load_ratings().groupby('movieId')['rating'].mean().reset_index()
    result = result.merge(ratings_stats, on='movieId', how='left').rename(columns={'rating': 'avg_rating'})
    result['avg_rating'] = result['avg_rating'].fillna(result['score']).round(1)
    
    return result[['movieId', 'title', 'genres', 'avg_rating', 'score', 'reason']]
