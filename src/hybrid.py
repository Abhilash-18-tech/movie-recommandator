import pandas as pd
from src.collaborative import get_user_recommendations
from src.content_based import recommend as content_recommend
from src.load_data import load_movies, load_ratings
import sqlite3
import os

DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "movie_app.db"))

def get_hybrid_recommendations(user_id, top_n=10):
    """
    Hybrid Recommender combining Collaborative Filtering and Content-Based.
    """
    # 1. Get CF recommendations
    cf_recs = get_user_recommendations(user_id, top_n=top_n*2)
    if cf_recs.empty or cf_recs['reason'].iloc[0].startswith("Highly rated"):
        # If CF falls back to popularity, just return it
        return cf_recs.head(top_n)
        
    cf_recs['cf_score'] = cf_recs['score']
    
    # 2. Get User's top rated movies from DB
    try:
        conn = sqlite3.connect(DB_PATH)
        user_ratings = pd.read_sql_query("SELECT movie_id as movieId, rating FROM user_ratings WHERE user_id = ?", conn, params=(user_id,))
        conn.close()
    except:
        user_ratings = pd.DataFrame()
        
    if user_ratings.empty:
        # If no ratings, just return CF
        return cf_recs.head(top_n)
        
    # Get top 3 rated movies
    top_movies = user_ratings.sort_values('rating', ascending=False).head(3)
    movies = load_movies()
    
    content_recs_list = []
    for _, row in top_movies.iterrows():
        movie_info = movies[movies['movieId'] == row['movieId']]
        if not movie_info.empty:
            title = movie_info.iloc[0]['title']
            try:
                # Get content recs
                c_recs = content_recommend(title, top_n=10)
                # Normalize content similarity to match rating scale (roughly)
                # similarity is usually 0-1, multiply by 5
                c_recs['cb_score'] = c_recs['similarity'] * 5.0
                content_recs_list.append(c_recs)
            except ValueError:
                pass
                
    if not content_recs_list:
        return cf_recs.head(top_n)
        
    cb_recs = pd.concat(content_recs_list).groupby('movieId', as_index=False).agg({'cb_score': 'max'})
    
    # Combine
    combined = pd.merge(cf_recs[['movieId', 'cf_score', 'title', 'genres', 'avg_rating']], cb_recs, on='movieId', how='outer')
    
    combined['cf_score'] = combined['cf_score'].fillna(0)
    combined['cb_score'] = combined['cb_score'].fillna(0)
    
    # Weighted average: 60% CF, 40% CB
    combined['score'] = (combined['cf_score'] * 0.6) + (combined['cb_score'] * 0.4)
    
    # Fill missing info
    all_movies = load_movies()
    combined = combined.drop(columns=['title', 'genres']).merge(all_movies, on='movieId', how='left')
    
    # Sort and take top N
    final_recs = combined.sort_values('score', ascending=False).head(top_n)
    
    # Reason
    final_recs['reason'] = "Based on your watch history and similar users"
    
    # We might need to ensure avg_rating exists
    if 'avg_rating' not in final_recs.columns or final_recs['avg_rating'].isnull().all():
        ratings_stats = load_ratings().groupby('movieId')['rating'].mean().reset_index()
        final_recs = final_recs.merge(ratings_stats, on='movieId', how='left').rename(columns={'rating_y': 'avg_rating', 'rating_x': 'avg_rating_old'})
        if 'avg_rating_old' in final_recs.columns:
            final_recs['avg_rating'] = final_recs['avg_rating'].fillna(final_recs['avg_rating_old'])
            final_recs = final_recs.drop(columns=['avg_rating_old'])
            
    final_recs['avg_rating'] = final_recs['avg_rating'].fillna(final_recs['score']).round(1)
    
    return final_recs[['movieId', 'title', 'genres', 'avg_rating', 'score', 'reason']]
