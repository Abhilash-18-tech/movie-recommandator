import streamlit as st

def apply_custom_styles():
    """
    Applies custom CSS to the Streamlit app to meet the premium design requirements.
    Colors:
      Dark charcoal: #1E1E1E
      Soft white: #F5F5F5
      Slate gray: #6B7280
      Accent gold: #D4AF37
    """
    st.markdown(
        """
        <style>
        /* Overall App styling */
        .stApp {
            background-color: #1E1E1E;
            color: #F5F5F5;
            font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
        }
        
        /* Headers */
        h1, h2, h3, h4, h5, h6 {
            color: #F5F5F5 !important;
            font-weight: 600 !important;
        }
        
        h1 {
            color: #D4AF37 !important; /* Accent gold for main titles */
        }
        
        /* Sidebar styling */
        [data-testid="stSidebar"] {
            background-color: #121212;
            border-right: 1px solid #333333;
        }
        
        /* Sidebar text */
        [data-testid="stSidebar"] * {
            color: #F5F5F5 !important;
        }
        
        /* Buttons */
        div.stButton > button:first-child {
            background-color: #D4AF37;
            color: #1E1E1E !important;
            border: none;
            border-radius: 4px;
            font-weight: bold;
            padding: 0.5rem 1rem;
            transition: all 0.3s ease;
        }
        div.stButton > button:first-child:hover {
            background-color: #F5F5F5;
            color: #1E1E1E !important;
            box-shadow: 0 4px 8px rgba(212, 175, 55, 0.4);
            transform: translateY(-2px);
            border: none;
        }
        
        /* Input fields */
        .stTextInput > div > div > input, .stPasswordInput > div > div > input {
            background-color: #2A2A2A;
            color: #F5F5F5;
            border: 1px solid #6B7280;
        }
        .stTextInput > div > div > input:focus, .stPasswordInput > div > div > input:focus {
            border-color: #D4AF37;
            box-shadow: 0 0 0 1px #D4AF37;
        }
        
        /* Premium Card Layout */
        .movie-card {
            background: linear-gradient(145deg, #2A2A2A, #1A1A1A);
            border-left: 4px solid #D4AF37;
            border-radius: 8px;
            padding: 1.5rem;
            margin-bottom: 1.5rem;
            box-shadow: 0 4px 6px rgba(0,0,0,0.3);
            transition: transform 0.2s ease, box-shadow 0.2s ease;
        }
        .movie-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 8px 15px rgba(0,0,0,0.5);
        }
        .movie-title {
            color: #D4AF37;
            font-size: 1.4rem;
            font-weight: bold;
            margin-bottom: 0.5rem;
        }
        .movie-meta {
            color: #6B7280;
            font-size: 0.9rem;
            margin-bottom: 1rem;
        }
        .movie-score {
            display: inline-block;
            background-color: rgba(212, 175, 55, 0.2);
            color: #D4AF37;
            padding: 4px 10px;
            border-radius: 20px;
            font-weight: bold;
            font-size: 0.85rem;
        }
        .movie-reason {
            margin-top: 1rem;
            font-style: italic;
            color: #F5F5F5;
            font-size: 0.95rem;
        }
        
        /* Metric cards in dashboard */
        div[data-testid="metric-container"] {
            background-color: #2A2A2A;
            border: 1px solid #333333;
            border-radius: 8px;
            padding: 1rem;
            box-shadow: 0 2px 4px rgba(0,0,0,0.2);
        }
        
        /* Tabs styling */
        .stTabs [data-baseweb="tab-list"] {
            gap: 24px;
        }
        .stTabs [data-baseweb="tab"] {
            height: 50px;
            white-space: pre-wrap;
            background-color: transparent;
            border-radius: 4px 4px 0 0;
            gap: 1px;
            padding-top: 10px;
            padding-bottom: 10px;
            color: #6B7280;
        }
        .stTabs [aria-selected="true"] {
            background-color: rgba(212, 175, 55, 0.1) !important;
            border-bottom: 2px solid #D4AF37 !important;
            color: #D4AF37 !important;
            font-weight: bold;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

def render_movie_card(title, genres, avg_rating, score, reason):
    """
    Renders a premium HTML card for a movie recommendation.
    """
    html = f"""
    <div class="movie-card">
        <div class="movie-title">{title}</div>
        <div class="movie-meta">
            <span>🎭 {genres}</span> &nbsp;|&nbsp; 
            <span>⭐ {avg_rating} / 5.0</span>
        </div>
        <div class="movie-score">Match Score: {score:.2f}</div>
        <div class="movie-reason">💡 {reason}</div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)
