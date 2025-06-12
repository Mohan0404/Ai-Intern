import os
import pickle
import glob
import base64
import json
from bs4 import BeautifulSoup
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# --- Configuration ---
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']
CREDENTIALS_FILE = 'credentials.json'
TOKEN_DIR = 'tokens'
OUTPUT_FILE = 'email_bodies.jsonl'  # Output to be used for NLP model


# --- Authentication Helpers ---
def list_cached_accounts():
    os.makedirs(TOKEN_DIR, exist_ok=True)
    tokens = glob.glob(os.path.join(TOKEN_DIR, '*.pickle'))
    return [os.path.basename(f).replace('.pickle', '') for f in tokens]

def choose_account():
    accounts = list_cached_accounts()
    if accounts:
        print("\nChoose an account or sign in with a new one:")
        for i, acc in enumerate(accounts):
            print(f"{i + 1}. {acc}")
        print(f"{len(accounts) + 1}. Sign in with a new account")

        choice = int(input("Enter your choice: "))
        if 1 <= choice <= len(accounts):
            return accounts[choice - 1]
    return authenticate_new_account()

def authenticate_new_account():
    flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
    creds = flow.run_local_server(port=8888, access_type='offline', prompt='consent')
    service = build('gmail', 'v1', credentials=creds)
    profile = service.users().getProfile(userId='me').execute()
    email = profile['emailAddress']
    token_path = os.path.join(TOKEN_DIR, f"{email}.pickle")
    with open(token_path, 'wb') as token_file:
        pickle.dump(creds, token_file)
    return email

def load_credentials(email):
    token_path = os.path.join(TOKEN_DIR, f"{email}.pickle")
    try:
        with open(token_path, 'rb') as token_file:
            creds = pickle.load(token_file)
        if not creds.valid or not creds.refresh_token:
            print(f"⚠️ Token for {email} is invalid or missing refresh token. Re-authenticating...")
            raise Exception("Force Reauth")
        return creds
    except:
        if os.path.exists(token_path):
            os.remove(token_path)
        return load_credentials(authenticate_new_account())


# --- Email Extraction Helpers ---
def get_email_body(payload):
    parts = payload.get('parts')
    if parts:
        for part in parts:
            if part['mimeType'] == 'text/plain' and 'data' in part['body']:
                data = part['body']['data']
                return base64.urlsafe_b64decode(data).decode('utf-8')
            elif part['mimeType'] == 'text/html' and 'data' in part['body']:
                html = base64.urlsafe_b64decode(part['body']['data']).decode('utf-8')
                return BeautifulSoup(html, "html.parser").get_text()
    elif 'data' in payload.get('body', {}):
        body = payload['body']['data']
        return base64.urlsafe_b64decode(body).decode('utf-8')
    return "(No content found)"

def read_inbox_and_save(creds):
    service = build('gmail', 'v1', credentials=creds)
    results = service.users().messages().list(userId='me', maxResults=10).execute()
    messages = results.get('messages', [])

    output = []
    for i, msg in enumerate(messages, start=1):
        msg_data = service.users().messages().get(userId='me', id=msg['id'], format='full').execute()
        payload = msg_data['payload']
        headers = payload.get("headers", [])
        sender = next((h['value'] for h in headers if h['name'].lower() == 'from'), "Unknown")
        body = get_email_body(payload)

        gmail_id = msg_data['id']
        gmail_link = f'https://mail.google.com/mail/u/0/#inbox/{gmail_id}'

        output.append({
            "email_number": i,
            "id": gmail_id,
            "sender": sender,
            "body": body.strip(),
            "link": gmail_link
        })

    # Save to file
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        for email in output:
            f.write(json.dumps(email, ensure_ascii=False) + "\n")

    print(f"\n✅ Saved email bodies with links to: {OUTPUT_FILE}")


# --- Main Entry ---
def main():
    os.makedirs(TOKEN_DIR, exist_ok=True)
    selected_email = choose_account()
    creds = load_credentials(selected_email)
    read_inbox_and_save(creds)

if __name__ == '__main__':
    main()
