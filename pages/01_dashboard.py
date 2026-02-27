import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from utils.auth import require_role
from utils.api_client import api_get

require_role('ADMIN')
st.title('📊 Dashboard Analytics')
stats, err = api_get('/dashboard/stats')
if err:
    st.error(f'Failed to load dashboard: {err}')
    st.stop()
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric('Total Patients', stats['totalPatients'])
with col2:
    st.metric('Total Doctors', stats['totalDoctors'])
with col3:
    st.metric('Appointments Today', stats['appointmentsToday'])
with col4:
    st.metric('Pending', stats['pendingAppointments'])
st.divider()
col5, col6 = st.columns(2)
with col5:
    st.metric('Total Revenue', f"${stats['totalRevenue']:,.2f}")
with col6:
    st.metric('Pending Revenue', f"${stats['pendingRevenue']:,.2f}")
