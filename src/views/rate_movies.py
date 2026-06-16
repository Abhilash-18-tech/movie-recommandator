import streamlit as st
from src.database import save_rating, get_user_ratings
from src.load_data import load_movies

def render_rate_movies():
    """
    Renders the movie rating interface.
    """
    st.markdown("<h2>Rate Movies</h2>", unsafe_allow_html=True)
    st.write("Rate movies you've watched to improve your personalized recommendations.")
    
    movies = load_movies()
    user_id = st.session_state.user['id']
    
    # Get previously rated movies to show current ratings
    past_ratings = get_user_ratings(user_id)
    rated_dict = {r['movie_id']: r['rating'] for r in past_ratings}
    
    # Search functionality
    search_query = st.text_input("🔍 Search for a movie by title...")
    
    if search_query:
        # Filter movies
        results = movies[movies['title'].str.contains(search_query, case=False, na=False)].head(10)
        
        if results.empty:
            st.warning("No movies found matching your search.")
        else:
            st.write(f"Found {len(results)} movies:")
            
            for _, row in results.iterrows():
                movie_id = row['movieId']
                title = row['title']
                genres = row['genres']
                
                # Container for each movie
                with st.container():
                    col1, col2, col3 = st.columns([3, 1, 1])
                    
                    with col1:
                        st.markdown(f"**{title}**<br><small>{genres}</small>", unsafe_allow_html=True)
                        
                    with col2:
                        # Find previous rating if it exists
                        current_rating = rated_dict.get(movie_id, 0.0)
                        
                        # Use a slider for stars
                        rating_key = f"rating_{movie_id}"
                        new_rating = st.slider("Rating", min_value=0.5, max_value=5.0, step=0.5, 
                                               value=float(current_rating) if current_rating > 0 else 3.0, 
                                               key=rating_key, label_visibility="collapsed")
                        
                    with col3:
                        if st.button("Save Rating", key=f"btn_{movie_id}"):
                            success = save_rating(user_id, movie_id, new_rating)
                            if success:
                                st.success("Saved!")
                            else:
                                st.error("Error")
                                
                    st.markdown("---")
