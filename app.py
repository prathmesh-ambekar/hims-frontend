import streamlit as st
from config import APP_TITLE, PAGE_ICON
from utils.auth import is_authenticated, get_role, clear_session, set_session
from utils.api_client import api_post

st.set_page_config(
    page_title=APP_TITLE,
    page_icon=PAGE_ICON,
    layout='wide',
    initial_sidebar_state='expanded'
)

def login_page():
    st.title(f'{PAGE_ICON} {APP_TITLE}')
    st.subheader('Login to your account')
    tab1, tab2 = st.tabs(['Login', 'Register'])

    with tab1:
        with st.form('login_form'):
            username = st.text_input('Username')
            password = st.text_input('Password', type='password')
            submitted = st.form_submit_button('Login', type='primary')
            if submitted:
                if not username or not password:
                    st.error('Please enter username and password')
                else:
                    data, error = api_post('/auth/login', {
                        'username': username,
                        'password': password
                    })
                    if error:
                        st.error(f'Login failed: {error}')
                    else:
                        set_session(data['token'], data)
                        st.success('Login successful!')
                        st.rerun()

    with tab2:
        with st.form('register_form'):
            reg_username = st.text_input('Username')
            reg_email    = st.text_input('Email')
            reg_password = st.text_input('Password', type='password')
            reg_role     = st.selectbox('Role', ['PATIENT', 'DOCTOR'])
            reg_submit   = st.form_submit_button('Register', type='primary')
            if reg_submit:
                data, error = api_post('/auth/register', {
                    'username': reg_username,
                    'email': reg_email,
                    'password': reg_password,
                    'role': reg_role
                })
                if error:
                    st.error(f'Registration failed: {error}')
                else:
                    set_session(data['token'], data)
                    st.success('Registered successfully!')
                    st.rerun()

def sidebar():
    with st.sidebar:
        st.markdown(f'### {PAGE_ICON} HIMS')
        role = get_role()
        username = st.session_state.get('username', '')
        st.markdown(f'**{username}** ({role})')
        st.divider()
        if role == 'ADMIN':
            st.page_link('pages/01_dashboard.py', label='📊 Dashboard')
        if role in ['ADMIN', 'DOCTOR']:
            st.page_link('pages/02_patients.py', label='🧑 Patients')
            st.page_link('pages/03_doctors.py', label='👨 Doctors')
        st.page_link('pages/04_appointments.py', label='📅 Appointments')
        if role == 'ADMIN':
            st.page_link('pages/05_billing.py', label='💰 Billing')
        st.page_link('pages/06_lab_reports.py', label='🔬 Lab Reports')
        st.divider()
        if st.button('Logout', type='secondary'):
            clear_session()
            st.rerun()

def main():
    if not is_authenticated():
        login_page()
    else:
        sidebar()
        st.title('Welcome to HIMS 🏥')
        role = get_role()
        username = st.session_state.get('username', '')
        st.success(f'Logged in as **{username}** with role **{role}**')
        st.info('Use the sidebar to navigate.')

if __name__ == '__main__':
    main()
