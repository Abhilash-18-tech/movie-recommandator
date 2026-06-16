import streamlit as st
import time
from src.ui_styles import render_movie_card
from src.popularity import get_popular_movies
from src.collaborative import get_user_recommendations
from src.hybrid import get_hybrid_recommendations
from src.content_based import recommend as content_recommend
from src.database import get_user_ratings
from src.load_data import load_movies

def render_recommendations():
    """
    Renders the recommendations page with multiple methods.
    """
    st.markdown("<h2>Movie Recommendations</h2>", unsafe_allow_html=True)
    st.write("Discover movies tailored to your taste using our different recommendation engines.")
    
    user_id = st.session_state.user['id']
    
    # Method selector
    method = st.selectbox(
        "Select Recommendation Engine:",
        ["Popularity Based", "Content Based", "Collaborative Filtering", "Hybrid Recommender"]
    )
    
    st.markdown("<hr>", unsafe_allow_html=True)
    
    with st.spinner("Generating your personalized recommendations..."):
        # We use a small sleep just for the "premium" UI feel
        time.sleep(0.5) 
        
        try:
            if method == "Popularity Based":
                recs = get_popular_movies(top_n=10)
                if not recs.empty:
                    for _, row in recs.iterrows():
                        render_movie_card(
                            title=row['title'],
                            genres=row['genres'],
                            avg_rating=round(row['avg_rating'], 1),
                            score=round(row['score'], 2),
                            reason=row['reason']
                        )
            
            elif method == "Content Based":
                st.info("Content-based filtering finds movies similar to one you already like.")
                
                # Let user pick a seed movie from their highly rated movies or a general list
                ratings = get_user_ratings(user_id)
                movies = load_movies()
                
                seed_title = "Toy Story (1995)" # Default
                
                if ratings:
                    # Get top rated movie
                    best_rating = max(ratings, key=lambda x: x['rating'])
                    best_movie = movies[movies['movieId'] == best_rating['movie_id']]
                    if not best_movie.empty:
                        seed_title = best_movie.iloc[0]['title']
                        
                search_query = st.text_input("Find movies similar to:", value=seed_title)
                
                if search_query:
                    # Find exact title match if possible
                    matches = movies[movies['title'].str.contains(search_query, case=False, na=False)]
                    if not matches.empty:
                        exact_title = matches.iloc[0]['title']
                        if exact_title != search_query:
                            st.write(f"Showing results for: **{exact_title}**")
                            
                        recs = content_recommend(exact_title, top_n=10)
                        
                        # Add avg rating for display since content_recs only returns similarity
                        from src.load_data import load_ratings
                        ratings_stats = load_ratings().groupby('movieId')['rating'].mean().reset_index()
                        recs = recs.merge(ratings_stats, on='movieId', how='left').rename(columns={'rating': 'avg_rating'})
                        recs['avg_rating'] = recs['avg_rating'].fillna(3.0)
                        
                        for _, row in recs.iterrows():
                            render_movie_card(
                                title=row['title'],
                                genres=row['genres'],
                                avg_rating=round(row['avg_rating'], 1),
                                score=row['similarity'] * 5.0, # Scale to 5 for UI consistency
                                reason=f"Because it has similar genres and tags to {exact_title}"
                            )
                    else:
                        st.warning("Movie not found in database. Try another title.")
                        
            elif method == "Collaborative Filtering":
                recs = get_user_recommendations(user_id, top_n=10)
                for _, row in recs.iterrows():
                    render_movie_card(
                        title=row['title'],
                        genres=row['genres'],
                        avg_rating=round(row['avg_rating'], 1),
                        score=round(row['score'], 2),
                        reason=row.get('reason', "Users with similar taste liked this")
                    )
                    
            elif method == "Hybrid Recommender":
                recs = get_hybrid_recommendations(user_id, top_n=10)
                for _, row in recs.iterrows():
                    render_movie_card(
                        title=row['title'],
                        genres=row['genres'],
                        avg_rating=round(row['avg_rating'], 1),
                        score=round(row['score'], 2),
                        reason=row.get('reason', "Recommended by our Hybrid Engine")
                    )
                    
        except Exception as e:
            st.error(f"An error occurred while generating recommendations: {e}")
