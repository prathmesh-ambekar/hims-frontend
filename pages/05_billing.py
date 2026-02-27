import streamlit as st
import pandas as pd
from utils.auth import require_role
from utils.api_client import api_get, api_post, api_put

require_role('ADMIN')
st.title('💰 Billing Management')

tab1, tab2 = st.tabs(['All Bills', 'Create Bill'])

with tab1:
    bills, err = api_get('/bills')
    if err:
        st.error(f'Error: {err}')
    elif bills:
        df = pd.DataFrame(bills)[['id','patientName','totalAmount','paidAmount','status','dueDate']]
        df.columns = ['ID','Patient','Total','Paid','Status','Due Date']
        st.dataframe(df, use_container_width=True)
    else:
        st.info('No bills found.')

with tab2:
    with st.form('create_bill_form'):
        col1, col2 = st.columns(2)
        with col1:
            patient_id   = st.number_input('Patient ID *', min_value=1, step=1)
            total_amount = st.number_input('Total Amount *', min_value=0.0, step=100.0)
            description  = st.text_area('Description')
        with col2:
            appointment_id = st.number_input('Appointment ID (optional)', min_value=0, step=1)
            paid_amount    = st.number_input('Paid Amount', min_value=0.0, step=100.0)
            due_date       = st.date_input('Due Date')
        submitted = st.form_submit_button('Create Bill', type='primary')
        if submitted:
            result, err = api_post('/bills', {
                'patientId': patient_id,
                'appointmentId': appointment_id if appointment_id > 0 else None,
                'totalAmount': total_amount,
                'paidAmount': paid_amount,
                'description': description,
                'dueDate': str(due_date)
            })
            if err:
                st.error(f'Error: {err}')
            else:
                st.success(f'Bill created! ID: {result["id"]}')
