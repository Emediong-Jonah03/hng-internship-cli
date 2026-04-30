import os
import requests
from insighta.auth import load_credentials, refresh_if_needed, clear_credentials, BACKEND_URL

def get_headers():
    creds = load_credentials()
    if not creds:
        return None, "Not logged in. Run: insighta login"
    token = creds.get("access_token")
    if not token:
        token = refresh_if_needed()
    if not token:
        return None, "Session expired. Run: insighta login"
    return {
        "Authorization": f"Bearer {token}",
        "X-API-Version": "1",
    }, None

def api_get(path: str, params: dict = {}):
    headers, err = get_headers()
    if err:
        return None, err
    resp = requests.get(f"{BACKEND_URL}/api{path}", headers=headers, params=params)
    if resp.status_code == 401:
        token = refresh_if_needed()
        if token:
            headers["Authorization"] = f"Bearer {token}"
            resp = requests.get(f"{BACKEND_URL}/api{path}", headers=headers, params=params)
    return resp, None

def api_post(path: str, body: dict):
    headers, err = get_headers()
    if err:
        return None, err
    resp = requests.post(f"{BACKEND_URL}/api{path}", headers=headers, json=body)
    return resp, None