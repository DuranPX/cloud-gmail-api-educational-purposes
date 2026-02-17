from __future__ import print_function
import base64
from email.mime.text import MIMEText
import os
import pickle
from flask import Flask, request, jsonify

from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# Alcance de la API (permite enviar correos)
SCOPES = ['https://www.googleapis.com/auth/gmail.send']

app = Flask(__name__)

@app.route('/send_email', methods=['POST']) # This is a route to send emails, added for testing purposes
def send_email():
    data = request.json
    email = data.get('email')
    body = data.get('body')
    message = create_message(
        sender="put here your email",
        to=email,
        subject="Prueba Gmail API",
        message_text=body
    )
    send_message(service, 'me', message)
    return jsonify({'message': 'Email sent successfully'})


def authenticate_gmail():
    creds = None
    # Cargar credenciales si ya existen
    if os.path.exists('confidencial/token.pickle'):
        with open('confidencial/token.pickle', 'rb') as token:
            creds = pickle.load(token)
    # Si no hay credenciales válidas, iniciar flujo OAuth
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file('confidencial/credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        with open('confidencial/token.pickle', 'wb') as token:
            pickle.dump(creds, token)
    return creds

def create_message(sender, to, subject, message_text):
    message = MIMEText(message_text)
    message['to'] = to
    message['from'] = sender
    message['subject'] = subject
    raw_message = base64.urlsafe_b64encode(message.as_bytes())
    return {'raw': raw_message.decode()}

def send_message(service, user_id, message):
    try:
        sent_message = service.users().messages().send(userId=user_id, body=message).execute()
        print(f"Mensaje enviado. ID: {sent_message['id']}")
        return sent_message
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    creds = authenticate_gmail()
    service = build('gmail', 'v1', credentials=creds)
    app.run(debug=True)
    
    """
    (don't pay attention about this)
    mensaje = create_message(
        sender="put here your email",
        to="put here the email",
        subject="Prueba Gmail API",
        message_text="Hola, este es un correo enviado con la Gmail API en Python."
    )
    send_message(service, 'me', mensaje)
    """

