import requests
import streamlit as st
from config import API_BASE_URL

def get_headers():
    token = st.session_state.get('token')
    if not token:
        return {}
    return {
        'Authorization': f'Bearer {token}',
        'Content-Type': 'application/json'
    }

def api_get(endpoint, params=None):
    try:
        response = requests.get(
            f'{API_BASE_URL}{endpoint}',
            headers=get_headers(),
            params=params,
            timeout=10
        )
        response.raise_for_status()
        return response.json(), None
    except requests.HTTPError as e:
        try:
            return None, e.response.json().get('message', str(e))
        except:
            return None, str(e)
    except requests.ConnectionError:
        return None, 'Cannot connect to server. Ensure backend is running on port 8080.'
    except Exception as e:
        return None, str(e)

def api_post(endpoint, data=None, files=None):
    try:
        headers = get_headers()
        if files:
            headers.pop('Content-Type', None)
            response = requests.post(
                f'{API_BASE_URL}{endpoint}',
                headers=headers,
                data=data,
                files=files,
                timeout=30
            )
        else:
            response = requests.post(
                f'{API_BASE_URL}{endpoint}',
                headers=headers,
                json=data,
                timeout=10
            )
        response.raise_for_status()
        return response.json(), None
    except requests.HTTPError as e:
        try:
            return None, e.response.json().get('message', str(e))
        except:
            return None, str(e)
    except Exception as e:
        return None, str(e)

def api_put(endpoint, data):
    try:
        response = requests.put(
            f'{API_BASE_URL}{endpoint}',
            headers=get_headers(),
            json=data,
            timeout=10
        )
        response.raise_for_status()
        return response.json(), None
    except requests.HTTPError as e:
        try:
            return None, e.response.json().get('message', str(e))
        except:
            return None, str(e)
    except Exception as e:
        return None, str(e)

def api_delete(endpoint):
    try:
        response = requests.delete(
            f'{API_BASE_URL}{endpoint}',
            headers=get_headers(),
            timeout=10
        )
        response.raise_for_status()
        return True, None
    except requests.HTTPError as e:
        try:
            return False, e.response.json().get('message', str(e))
        except:
            return False, str(e)
    except Exception as e:
        return False, str(e)
