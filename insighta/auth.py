from dotenv import load_dotenv
load_dotenv()

import json
import os
import hashlib
import base64
import secrets
import threading
import webbrowser
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse, parse_qs
import requests

CREDENTIALS_PATH = Path.home() / ".insighta" / "credentials.json"
BACKEND_URL = os.getenv("BACKEND_URL")

def save_credentials(data: dict):
    CREDENTIALS_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(CREDENTIALS_PATH, "w") as f:
        json.dump(data, f)

def load_credentials() -> dict | None:
    if not CREDENTIALS_PATH.exists():
        return None
    with open(CREDENTIALS_PATH) as f:
        return json.load(f)

def clear_credentials():
    if CREDENTIALS_PATH.exists():
        CREDENTIALS_PATH.unlink()

def generate_pkce():
    verifier = secrets.token_urlsafe(64)
    challenge = (
        base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest())
        .rstrip(b"=")
        .decode()
    )
    return verifier, challenge

def get_valid_token() -> str | None:
    creds = load_credentials()
    if not creds:
        return None
    # Try access token first, then refresh
    token = creds.get("access_token")
    if token:
        return token
    return None

def refresh_if_needed() -> str | None:
    creds = load_credentials()
    if not creds:
        return None
    refresh_token = creds.get("refresh_token")
    if not refresh_token:
        return None
    resp = requests.post(f"{BACKEND_URL}/auth/refresh", json={"refresh_token": refresh_token})
    if resp.status_code == 200:
        data = resp.json()
        creds["access_token"] = data["access_token"]
        creds["refresh_token"] = data["refresh_token"]
        save_credentials(creds)
        return data["access_token"]
    clear_credentials()
    return None

def login():
    verifier, challenge = generate_pkce()
    callback_result = {}

    class CallbackHandler(BaseHTTPRequestHandler):
        def do_GET(self):
            parsed = urlparse(self.path)
            params = parse_qs(parsed.query)
            callback_result["code"] = params.get("code", [None])[0]
            callback_result["state"] = params.get("state", [None])[0]
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"Login successful. Return to your terminal.")

        def log_message(self, *args):
            pass

    server = HTTPServer(("localhost", 8080), CallbackHandler)
    thread = threading.Thread(target=server.handle_request)
    thread.start()

    webbrowser.open(f"{BACKEND_URL}/auth/github?code_challenge={challenge}&source=cli")
    thread.join()

    code = callback_result.get("code")
    state = callback_result.get("state")

    if not code or not state:
        print("Login failed. No code received.")
        return

    resp = requests.get(f"{BACKEND_URL}/auth/github/callback", params={
        "code": code,
        "state": state,
        "code_verifier": verifier,
    })

    if resp.status_code == 200:
        data = resp.json()
        save_credentials(data)
        print(f"Logged in as @{data['username']}")
    else:
        print(f"Login failed: {resp.text}")