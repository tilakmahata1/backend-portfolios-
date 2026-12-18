
import os
import logging
import base64
import requests

from email.message import EmailMessage as MIMEEmail

from django.core.validators import validate_email
from django.core.exceptions import ValidationError

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status

from .models import ContactMessage

logger = logging.getLogger(__name__)


def send_gmail_notification(name, visitor_email, subject, message):
    """Send a contact notification through Gmail API using HTTPS."""

    client_id = os.environ.get("GMAIL_CLIENT_ID")
    client_secret = os.environ.get("GMAIL_CLIENT_SECRET")
    refresh_token = os.environ.get("GMAIL_REFRESH_TOKEN")
    sender_email = os.environ.get("GMAIL_SENDER_EMAIL")
    recipient_email = os.environ.get("CONTACT_RECIPIENT_EMAIL")

    if not all([
        client_id,
        client_secret,
        refresh_token,
        sender_email,
        recipient_email,
    ]):
        raise ValueError("Gmail API environment variables are missing.")

    # Exchange refresh token for a short-lived access token.
    token_response = requests.post(
        "https://oauth2.googleapis.com/token",
        data={
            "client_id": client_id,
            "client_secret": client_secret,
            "refresh_token": refresh_token,
            "grant_type": "refresh_token",
        },
        timeout=(5, 10),
    )
    token_response.raise_for_status()
    access_token = token_response.json()["access_token"]

    # Build the email.
    email_message = MIMEEmail()
    email_message["To"] = recipient_email
    email_message["From"] = sender_email
    email_message["Reply-To"] = visitor_email
    email_message["Subject"] = f"Portfolio Contact: {subject}"

    email_message.set_content(
        f"""New portfolio contact message.

Name: {name}
Email: {visitor_email}
Subject: {subject}

Message:
{message}
"""
    )

    raw_message = base64.urlsafe_b64encode(
        email_message.as_bytes()
    ).decode("utf-8")

    # Send through Gmail API.
    response = requests.post(
        "https://gmail.googleapis.com/gmail/v1/users/me/messages/send",
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
        },
        json={"raw": raw_message},
        timeout=(5, 10),
    )
    response.raise_for_status()

    return response.json()


@api_view(["POST"])
@permission_classes([AllowAny])
def submit_contact(request):

    name = str(request.data.get("name", "")).strip()
    email = str(request.data.get("email", "")).strip()
    subject = str(request.data.get("subject", "")).strip()
    message = str(request.data.get("message", "")).strip()

    if not all([name, email, subject, message]):
        return Response(
            {"message": "All fields are required."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if (
        len(name) > 100
        or len(subject) > 200
        or len(message) > 5000
        or "\n" in subject
        or "\r" in subject
    ):
        return Response(
            {"message": "One or more fields are invalid or too long."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        validate_email(email)
    except ValidationError:
        return Response(
            {"message": "Please enter a valid email address."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        # Save the contact message first.
        contact = ContactMessage.objects.create(
            name=name,
            email=email,
            subject=subject,
            message=message,
        )

        # Send notification through Gmail API.
        send_gmail_notification(
            name=name,
            visitor_email=email,
            subject=subject,
            message=message,
        )

        logger.info("Gmail notification sent for contact ID %s", contact.id)

        return Response(
            {
                "message": "Your message has been sent successfully!",
                "id": contact.id,
            },
            status=status.HTTP_201_CREATED,
        )

    except Exception:
        logger.exception("Portfolio contact submission/email failed")

        return Response(
            {
                "message": (
                    "Your message may have been saved, but the email "
                    "notification failed. Please contact us another way."
                ),
                "id": contact.id if "contact" in locals() else None,
            },
            status=status.HTTP_502_BAD_GATEWAY,
        )
