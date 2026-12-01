"""Twilio SMS notifications."""
import threading
from tkinter import messagebox
from twilio.rest import Client
from config import TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_PHONE

def send_sms(to_number: str, body: str):
    if not all((TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_PHONE, to_number)):
        return

    def _send():
        try:
            client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
            client.messages.create(body=body, from_=TWILIO_PHONE, to=to_number)
        except Exception as exc:
            try:
                messagebox.showwarning("SMS warning", f"Failed to send SMS to {to_number}\\n{exc}")
            except Exception:
                pass

    threading.Thread(target=_send, daemon=True).start()
