import streamlit as st
import pandas as pd
from utils.auth import require_auth, get_role
from utils.api_client import api_get, api_post

require_auth()
st.title('🔬 Lab Reports')

role = get_role()
tabs = ['View Reports', 'Upload Report'] if role in ['ADMIN', 'DOCTOR'] else ['View Reports']
tab_list = st.tabs(tabs)

with tab_list[0]:
    patient_id = st.number_input('Enter Patient ID:', min_value=1, step=1)
    if st.button('Load Reports'):
        reports, err = api_get(f'/lab-reports/patient/{patient_id}')
        if err:
            st.error(err)
        elif reports:
            df = pd.DataFrame(reports)[['id','reportName','fileName','contentType','createdAt']]
            df.columns = ['ID','Report Name','File','Type','Uploaded At']
            st.dataframe(df, use_container_width=True)
        else:
            st.info('No lab reports found for this patient.')

if len(tab_list) > 1:
    with tab_list[1]:
        with st.form('upload_form'):
            up_patient_id  = st.number_input('Patient ID *', min_value=1, step=1)
            up_report_name = st.text_input('Report Name *', placeholder='e.g. Blood Test Results')
            up_file = st.file_uploader('Upload Report (PDF or Image)', type=['pdf','png','jpg','jpeg'])
            up_submit = st.form_submit_button('Upload', type='primary')
            if up_submit:
                if not up_report_name or not up_file:
                    st.error('Report name and file are required.')
                else:
                    result, err = api_post(
                        '/lab-reports/upload',
                        data={
                            'patientId': up_patient_id,
                            'reportName': up_report_name
                        },
                        files={'file': (up_file.name, up_file, up_file.type)}
                    )
                    if err:
                        st.error(f'Upload failed: {err}')
                    else:
                        st.success(f'Report uploaded! ID: {result["id"]}')
