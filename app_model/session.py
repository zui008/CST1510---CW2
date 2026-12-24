"""Login state, kept in st.session_state so it survives reruns."""
import streamlit as st


def init_session():
    st.session_state.setdefault("logged_in", False)
    st.session_state.setdefault("username", "")
    st.session_state.setdefault("role", "")


def log_in(username, role):
    st.session_state.update(logged_in=True, username=username, role=role)


def log_out():
    st.session_state.update(logged_in=False, username="", role="")


def require_login():
    """Stop the page here if nobody is logged in."""
    init_session()
    if not st.session_state["logged_in"]:
        st.warning("Please log in first (open the main page).")
        st.stop()
