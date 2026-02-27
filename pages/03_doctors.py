import streamlit as st
import pandas as pd
from utils.auth import require_auth, get_role
from utils.api_client import api_get, api_post

require_auth()
st.title('👨‍⚕️ Doctor Management')

tab1, tab2 = st.tabs(['Doctor List', 'Add Doctor'])

with tab1:
    doctors, err = api_get('/doctors')
    if err:
        st.error(f'Error: {err}')
    elif doctors:
        df = pd.DataFrame(doctors)[['id','fullName','specialization','qualification','phone','consultationFee']]
        df.columns = ['ID','Name','Specialization','Qualification','Phone','Fee']
        st.dataframe(df, use_container_width=True)
    else:
        st.info('No doctors found.')

with tab2:
    if get_role() != 'ADMIN':
        st.warning('Only ADMIN can add doctors.')
    else:
        with st.form('add_doctor_form'):
            col1, col2 = st.columns(2)
            with col1:
                first_name     = st.text_input('First Name *')
                specialization = st.text_input('Specialization *')
                license_no     = st.text_input('License Number *')
                fee            = st.number_input('Consultation Fee', min_value=0.0, step=50.0)
            with col2:
                last_name      = st.text_input('Last Name *')
                qualification  = st.text_input('Qualification *')
                phone          = st.text_input('Phone *')
                available_days = st.text_input('Available Days (e.g. MON,TUE,WED)')
            submitted = st.form_submit_button('Add Doctor', type='primary')
            if submitted:
                if not all([first_name, last_name, specialization, qualification, license_no, phone]):
                    st.error('All fields marked * are required.')
                else:
                    result, err = api_post('/doctors', {
                        'firstName': first_name,
                        'lastName': last_name,
                        'specialization': specialization,
                        'qualification': qualification,
                        'licenseNumber': license_no,
                        'phone': phone,
                        'consultationFee': fee,
                        'availableDays': available_days
                    })
                    if err:
                        st.error(f'Error: {err}')
                    else:
                        st.success(f'Doctor added! ID: {result["id"]}')
