import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from src.load_data import load_movies, load_ratings

@st.cache_data
def get_analytics_data():
    movies = load_movies()
    ratings = load_ratings()
    
    # Precompute some stats for performance
    movie_stats = ratings.groupby('movieId').agg(
        avg_rating=('rating', 'mean'),
        num_ratings=('rating', 'count')
    ).reset_index()
    
    merged = movies.merge(movie_stats, on='movieId', how='inner')
    return movies, ratings, merged

def render_analytics():
    """
    Renders the analytics dashboard with Plotly charts.
    """
    st.markdown("<h2>Platform Analytics</h2>", unsafe_allow_html=True)
    st.write("Explore insights from the MovieLens dataset powering our recommendation engine.")
    
    with st.spinner("Loading analytics data..."):
        movies, ratings, merged = get_analytics_data()
        
    # Set the dark theme template for plotly
    plotly_template = "plotly_dark"
    
    col1, col2 = st.columns(2)
    
    with col1:
        # 1. Rating Distribution Chart
        st.subheader("Rating Distribution")
        rating_counts = ratings['rating'].value_counts().sort_index().reset_index()
        rating_counts.columns = ['Rating', 'Count']
        
        fig1 = px.bar(rating_counts, x='Rating', y='Count', 
                     color_discrete_sequence=['#D4AF37'],
                     template=plotly_template)
        fig1.update_layout(margin=dict(l=20, r=20, t=30, b=20), paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig1, use_container_width=True)
        
    with col2:
        # 2. Popular Genres Chart
        st.subheader("Most Popular Genres")
        movies_exploded = movies.copy()
        movies_exploded['genre'] = movies_exploded['genres'].str.split('|')
        movies_exploded = movies_exploded.explode('genre')
        genre_counts = movies_exploded['genre'].value_counts().reset_index().head(10)
        genre_counts.columns = ['Genre', 'Count']
        
        fig2 = px.pie(genre_counts, values='Count', names='Genre', hole=0.4,
                     color_discrete_sequence=px.colors.sequential.YlOrBr,
                     template=plotly_template)
        fig2.update_layout(margin=dict(l=20, r=20, t=30, b=20), paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig2, use_container_width=True)
        
    st.markdown("<hr>", unsafe_allow_html=True)
    
    col3, col4 = st.columns(2)
    
    with col3:
        # 3. Top-rated movies chart
        st.subheader("Top Rated Movies (Min 50 Ratings)")
        top_movies = merged[merged['num_ratings'] >= 50].sort_values('avg_rating', ascending=False).head(10)
        
        fig3 = px.bar(top_movies, x='avg_rating', y='title', orientation='h',
                     color='avg_rating', color_continuous_scale='YlOrBr',
                     template=plotly_template)
        fig3.update_layout(yaxis={'categoryorder':'total ascending'}, margin=dict(l=20, r=20, t=30, b=20), 
                          paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig3, use_container_width=True)
        
    with col4:
        # 4. User activity (Ratings over time approximation if timestamp is available)
        st.subheader("User Activity (Ratings Count)")
        
        # User rating counts
        user_counts = ratings['userId'].value_counts().reset_index()
        user_counts.columns = ['UserId', 'RatingCount']
        
        fig4 = px.histogram(user_counts, x='RatingCount', nbins=50,
                           color_discrete_sequence=['#6B7280'],
                           template=plotly_template)
        fig4.update_layout(xaxis_title="Number of Ratings per User", yaxis_title="Number of Users",
                          margin=dict(l=20, r=20, t=30, b=20), paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig4, use_container_width=True)
