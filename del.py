from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
import os
import pickle

SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

def main():
    # Optional: Delete token.pickle to force re-authentication
    if os.path.exists('token.pickle'):
        os.remove('token.pickle')

    flow = InstalledAppFlow.from_client_secrets_file(
        'credentials.json', SCOPES)

    creds = flow.run_local_server(port=8888)

    # Save new credentials if needed (optional)
    with open('token.pickle', 'wb') as token:
        pickle.dump(creds, token)

    print("Authentication complete. Access token acquired.")

if __name__ == '__main__':
    main()
