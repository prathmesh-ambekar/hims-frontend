import streamlit as st
import pandas as pd
from utils.auth import require_role
from utils.api_client import api_get, api_post, api_put, api_delete

require_role('ADMIN', 'DOCTOR')
st.title('🧑‍⚕️ Patient Management')

tab1, tab2 = st.tabs(['Patient List', 'Add Patient'])

with tab1:
    search_q = st.text_input('Search by name or phone...', placeholder='Type to search')
    if search_q:
        patients, err = api_get('/patients/search', params={'q': search_q})
    else:
        patients, err = api_get('/patients')

    if err:
        st.error(f'Error: {err}')
    elif patients:
        df = pd.DataFrame(patients)[['id','fullName','gender','dateOfBirth','bloodGroup','phone']]
        df.columns = ['ID','Name','Gender','DOB','Blood Group','Phone']
        st.dataframe(df, use_container_width=True)
        st.divider()
        selected_id = st.number_input('Enter Patient ID to view/delete:', min_value=1, step=1)
        col1, col2 = st.columns(2)
        with col1:
            if st.button('View Details'):
                patient, err = api_get(f'/patients/{selected_id}')
                if err:
                    st.error(err)
                else:
                    st.json(patient)
        with col2:
            if st.button('Delete Patient', type='primary'):
                ok, err = api_delete(f'/patients/{selected_id}')
                if ok:
                    st.success('Patient deleted.')
                    st.rerun()
                else:
                    st.error(err)
    else:
        st.info('No patients found.')

with tab2:
    with st.form('add_patient_form'):
        col1, col2 = st.columns(2)
        with col1:
            first_name = st.text_input('First Name *')
            dob        = st.date_input('Date of Birth *')
            blood      = st.selectbox('Blood Group', ['','A+','A-','B+','B-','AB+','AB-','O+','O-'])
            address    = st.text_area('Address')
        with col2:
            last_name  = st.text_input('Last Name *')
            gender     = st.selectbox('Gender *', ['MALE','FEMALE','OTHER'])
            phone      = st.text_input('Phone *')
            emergency  = st.text_input('Emergency Contact')
        allergies = st.text_area('Known Allergies')
        submitted = st.form_submit_button('Add Patient', type='primary')
        if submitted:
            if not all([first_name, last_name, phone]):
                st.error('First name, last name, and phone are required.')
            else:
                result, err = api_post('/patients', {
                    'firstName': first_name,
                    'lastName': last_name,
                    'dateOfBirth': str(dob),
                    'gender': gender,
                    'bloodGroup': blood or None,
                    'phone': phone,
                    'address': address,
                    'emergencyContact': emergency,
                    'allergies': allergies
                })
                if err:
                    st.error(f'Error: {err}')
                else:
                    st.success(f'Patient added! ID: {result["id"]}')
