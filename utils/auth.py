import streamlit as st

def set_session(token, user_data):
    st.session_state['token'] = token
    st.session_state['user'] = user_data
    st.session_state['role'] = user_data.get('role')
    st.session_state['username'] = user_data.get('username')
    st.session_state['user_id'] = user_data.get('userId')
    st.session_state['authenticated'] = True

def clear_session():
    for key in ['token','user','role','username','user_id','authenticated']:
        st.session_state.pop(key, None)

def is_authenticated():
    return st.session_state.get('authenticated', False)

def get_role():
    return st.session_state.get('role', '')

def require_auth():
    if not is_authenticated():
        st.warning('Please login to access this page.')
        st.stop()

def require_role(*roles):
    require_auth()
    if get_role() not in roles:
        st.error('You do not have permission to view this page.')
        st.stop()
