import streamlit as st
import time
from src.database import login_user, register_user

def render_auth():
    """
    Renders the login and registration forms.
    """
    # Navigation back to landing
    if st.button("← Back to Home"):
        st.session_state.current_page = "landing"
        st.rerun()
        
    action = st.session_state.get("auth_action", "login")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("<br><br>", unsafe_allow_html=True)
        
        if action == "login":
            st.markdown("<h2>Sign In</h2>", unsafe_allow_html=True)
            with st.form("login_form"):
                username = st.text_input("Username")
                password = st.text_input("Password", type="password")
                submit = st.form_submit_button("Sign In", use_container_width=True)
                
                if submit:
                    if not username or not password:
                        st.error("Please enter both username and password.")
                    else:
                        with st.spinner("Authenticating..."):
                            user = login_user(username, password)
                            time.sleep(0.5) # Slight delay for UX
                            
                            if user:
                                st.session_state.user = user
                                st.session_state.current_page = "dashboard"
                                st.success("Login successful!")
                                time.sleep(0.5)
                                st.rerun()
                            else:
                                st.error("Invalid username or password.")
                                
            st.markdown("Don't have an account?")
            if st.button("Create an account"):
                st.session_state.auth_action = "register"
                st.rerun()
                
        else: # register
            st.markdown("<h2>Create an Account</h2>", unsafe_allow_html=True)
            with st.form("register_form"):
                username = st.text_input("Username")
                email = st.text_input("Email")
                password = st.text_input("Password", type="password")
                confirm_password = st.text_input("Confirm Password", type="password")
                
                submit = st.form_submit_button("Register", use_container_width=True)
                
                if submit:
                    if not username or not email or not password:
                        st.error("Please fill in all fields.")
                    elif password != confirm_password:
                        st.error("Passwords do not match.")
                    elif len(password) < 6:
                        st.error("Password must be at least 6 characters long.")
                    else:
                        with st.spinner("Creating account..."):
                            user_id = register_user(username, email, password)
                            if user_id:
                                st.success("Account created successfully! Please sign in.")
                                time.sleep(1)
                                st.session_state.auth_action = "login"
                                st.rerun()
                            else:
                                st.error("Username or email already exists.")
                                
            st.markdown("Already have an account?")
            if st.button("Sign In instead"):
                st.session_state.auth_action = "login"
                st.rerun()
