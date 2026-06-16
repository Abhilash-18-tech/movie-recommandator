import streamlit as st
import pandas as pd
from src.database import get_user_ratings, get_user_favorites
from src.load_data import load_movies

def render_dashboard():
    """
    Renders the dashboard with user statistics.
    """
    user = st.session_state.user
    st.markdown(f"<h2>Welcome back, {user['username']}!</h2>", unsafe_allow_html=True)
    st.markdown("<hr>", unsafe_allow_html=True)
    
    # Load user data
    ratings = get_user_ratings(user['id'])
    favorites = get_user_favorites(user['id'])
    movies = load_movies()
    
    # Metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Ratings", len(ratings))
    with col2:
        st.metric("Favorites Saved", len(favorites))
    with col3:
        avg_user_rating = sum([r['rating'] for r in ratings]) / len(ratings) if ratings else 0.0
        st.metric("Average Rating Given", f"{avg_user_rating:.1f} ★")
        
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Top Genres
    st.subheader("Your Favorite Genres")
    if ratings:
        # Convert ratings to df and merge with movies to find genres
        ratings_df = pd.DataFrame(ratings)
        user_movies = ratings_df.merge(movies, left_on='movie_id', right_on='movieId', how='left')
        
        # Split genres and explode
        user_movies['genres_split'] = user_movies['genres'].str.split('|')
        exploded = user_movies.explode('genres_split')
        
        # Calculate avg rating per genre
        genre_stats = exploded.groupby('genres_split').agg(
            avg_rating=('rating', 'mean'),
            count=('rating', 'count')
        ).reset_index()
        
        # Filter genres with at least 2 ratings (or 1 if very few)
        min_count = 2 if len(ratings) > 5 else 1
        top_genres = genre_stats[genre_stats['count'] >= min_count].sort_values('avg_rating', ascending=False).head(5)
        
        if not top_genres.empty:
            g_cols = st.columns(len(top_genres))
            for i, (_, row) in enumerate(top_genres.iterrows()):
                with g_cols[i]:
                    st.markdown(f"<div style='text-align:center; padding:10px; background-color:#2A2A2A; border-radius:5px; border-bottom:3px solid #D4AF37;'><b>{row['genres_split']}</b><br><small>{row['avg_rating']:.1f} ★</small></div>", unsafe_allow_html=True)
        else:
            st.info("Rate more movies to see your favorite genres!")
    else:
        st.info("You haven't rated any movies yet. Head over to 'Rate Movies' to get started!")
        
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Recent Activity
    st.subheader("Recent Activity")
    if ratings:
        recent = ratings[:5]
        recent_df = pd.DataFrame(recent).merge(movies, left_on='movie_id', right_on='movieId', how='left')
        
        for _, row in recent_df.iterrows():
            st.markdown(f"You rated **{row['title']}** - {row['rating']} ★")
    else:
        st.write("No recent activity.")
