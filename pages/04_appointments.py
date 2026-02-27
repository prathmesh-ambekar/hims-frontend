import streamlit as st
import pandas as pd
from utils.auth import require_auth, get_role
from utils.api_client import api_get, api_post

require_auth()
st.title('📅 Appointment Scheduling')

tab1, tab2 = st.tabs(['View Appointments', 'Schedule Appointment'])

with tab1:
    role = get_role()
    if role in ['ADMIN', 'DOCTOR']:
        appointments, err = api_get('/appointments')
    else:
        patient_id = st.session_state.get('user_id')
        appointments, err = api_get(f'/appointments/patient/{patient_id}')

    if err:
        st.error(f'Error: {err}')
    elif appointments:
        df = pd.DataFrame(appointments)[['id','patientName','doctorName','appointmentDate','appointmentTime','status','reason']]
        df.columns = ['ID','Patient','Doctor','Date','Time','Status','Reason']
        st.dataframe(df, use_container_width=True)

        if role in ['ADMIN', 'DOCTOR']:
            st.divider()
            col1, col2 = st.columns(2)
            with col1:
                appt_id = st.number_input('Appointment ID:', min_value=1, step=1)
            with col2:
                new_status = st.selectbox('New Status', ['SCHEDULED','COMPLETED','CANCELLED','NO_SHOW'])
            if st.button('Update Status', type='primary'):
                result, err = api_post(f'/appointments/{appt_id}/status?status={new_status}', {})
                if err:
                    from utils.api_client import get_headers
                    import requests
                    r = requests.patch(
                        f'http://localhost:8080/api/appointments/{appt_id}/status?status={new_status}',
                        headers=get_headers()
                    )
                    if r.ok:
                        st.success('Status updated!')
                        st.rerun()
                    else:
                        st.error(f'Error: {err}')
                else:
                    st.success('Status updated!')
                    st.rerun()
    else:
        st.info('No appointments found.')

with tab2:
    with st.form('schedule_form'):
        col1, col2 = st.columns(2)
        with col1:
            patient_id = st.number_input('Patient ID *', min_value=1, step=1)
            appt_date  = st.date_input('Appointment Date *')
            reason     = st.text_area('Reason *')
        with col2:
            doctor_id  = st.number_input('Doctor ID *', min_value=1, step=1)
            appt_time  = st.time_input('Appointment Time *')
            notes      = st.text_area('Notes')
        submitted = st.form_submit_button('Schedule Appointment', type='primary')
        if submitted:
            result, err = api_post('/appointments', {
                'patientId': patient_id,
                'doctorId': doctor_id,
                'appointmentDate': str(appt_date),
                'appointmentTime': str(appt_time),
                'reason': reason,
                'notes': notes
            })
            if err:
                st.error(f'Error: {err}')
            else:
                st.success(f'Appointment scheduled! ID: {result["id"]}')
