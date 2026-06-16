import streamlit as st

# Configure the page immediately (must be first Streamlit command)
st.set_page_config(
    page_title="Movie Recommendation System",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize Session State
if "current_page" not in st.session_state:
    st.session_state.current_page = "landing"
if "user" not in st.session_state:
    st.session_state.user = None

# Imports after page config
from src.ui_styles import apply_custom_styles
from src.views.landing import render_landing
from src.views.auth import render_auth
from src.views.dashboard import render_dashboard
from src.views.rate_movies import render_rate_movies
from src.views.recommendations import render_recommendations
from src.views.analytics import render_analytics

# Apply Custom CSS
apply_custom_styles()

def sidebar_navigation():
    """
    Renders the sidebar navigation for authenticated users.
    """
    with st.sidebar:
        st.markdown("<h2 style='text-align: center; color: #D4AF37;'>🎬 CineMatch</h2>", unsafe_allow_html=True)
        st.markdown("---")
        
        pages = ["Dashboard", "Rate Movies", "Recommendations", "Analytics"]
        
        # Map current_page to index for radio button default
        try:
            default_index = pages.index(st.session_state.current_page.title().replace("_", " "))
        except ValueError:
            default_index = 0
            
        selection = st.radio("Navigation", pages, index=default_index, label_visibility="collapsed")
        
        # Map selection back to state
        nav_mapping = {
            "Dashboard": "dashboard",
            "Rate Movies": "rate_movies",
            "Recommendations": "recommendations",
            "Analytics": "analytics"
        }
        
        if nav_mapping[selection] != st.session_state.current_page:
            st.session_state.current_page = nav_mapping[selection]
            st.rerun()
            
        st.markdown("---")
        st.write(f"Logged in as: **{st.session_state.user['username']}**")
        
        if st.button("Logout", use_container_width=True):
            st.session_state.user = None
            st.session_state.current_page = "landing"
            st.rerun()

def main():
    """
    Main application router.
    """
    if st.session_state.user is None:
        # Unauthenticated routes
        if st.session_state.current_page == "auth":
            render_auth()
        else:
            render_landing()
    else:
        # Authenticated routes
        sidebar_navigation()
        
        page = st.session_state.current_page
        
        if page == "dashboard":
            render_dashboard()
        elif page == "rate_movies":
            render_rate_movies()
        elif page == "recommendations":
            render_recommendations()
        elif page == "analytics":
            render_analytics()
        else:
            render_dashboard() # Fallback

if __name__ == "__main__":
    main()
# Triggered reload
