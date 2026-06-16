import streamlit as st

def render_landing():
    """
    Renders the landing page for unauthenticated users.
    """
    # Use columns to center the content
    col1, col2, col3 = st.columns([1, 6, 1])
    
    with col2:
        st.markdown("<h1 style='text-align: center; font-size: 3rem; margin-top: 2rem;'>Movie Recommendation System</h1>", unsafe_allow_html=True)
        st.markdown("<p style='text-align: center; font-size: 1.2rem; color: #6B7280; margin-bottom: 3rem;'>Discover your next favorite movie with our intelligent recommendation engine.</p>", unsafe_allow_html=True)
        
        # Add a banner or placeholder image using Markdown
        st.markdown("---")
        
        st.write("""
        ### Why use our platform?
        * 🎯 **Personalized Recommendations:** We use advanced collaborative filtering to find exactly what you'll love.
        * 📈 **Popularity Insights:** Discover trending movies that everyone is talking about.
        * 🔍 **Content-Based Suggestions:** Find movies similar to your absolute favorites.
        * ⚡ **Hybrid Engine:** Combines multiple AI techniques for the ultimate movie matching.
        """)
        
        st.markdown("<br><br>", unsafe_allow_html=True)
        
        # Center the buttons
        b_col1, b_col2, b_col3, b_col4 = st.columns([2, 2, 2, 2])
        with b_col2:
            if st.button("Sign In", use_container_width=True):
                st.session_state.current_page = "auth"
                st.session_state.auth_action = "login"
                st.rerun()
        with b_col3:
            if st.button("Register", use_container_width=True):
                st.session_state.current_page = "auth"
                st.session_state.auth_action = "register"
                st.rerun()
