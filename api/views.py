
import logging

from django.conf import settings
from django.core.mail import send_mail
from django.core.validators import validate_email
from django.core.exceptions import ValidationError

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status

logger = logging.getLogger(__name__)


@api_view(['POST'])
@permission_classes([AllowAny])
def submit_contact(request):

    name = str(request.data.get('name', '')).strip()
    email = str(request.data.get('email', '')).strip()
    subject = str(request.data.get('subject', '')).strip()
    message = str(request.data.get('message', '')).strip()

    if not all([name, email, subject, message]):
        return Response(
            {'message': 'All fields are required.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    if len(name) > 100 or len(subject) > 200 or len(message) > 5000:
        return Response(
            {'message': 'One or more fields exceed the allowed length.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        validate_email(email)
    except ValidationError:
        return Response(
            {'message': 'Please enter a valid email address.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    if '\n' in email or '\r' in email:
        return Response(
            {'message': 'Invalid email address.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    email_subject = f"Portfolio Contact: {subject}"

    email_message = f"""
You have received a new message from your portfolio website.

Name: {name}
Email: {email}
Subject: {subject}

Message:
{message}
"""

    try:
        recipient = settings.CONTACT_RECIPIENT_EMAIL

        if not recipient:
            raise ValueError("CONTACT_RECIPIENT_EMAIL is not configured.")

        send_mail(
            subject=email_subject,
            message=email_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[recipient],
            reply_to=[email],
            fail_silently=False,
        )

        return Response(
            {'message': 'Your message has been sent successfully!'},
            status=status.HTTP_200_OK
        )

    except Exception:
        logger.exception("Portfolio contact form email failed")

        return Response(
            {'message': 'Unable to send your message. Please try again later.'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
