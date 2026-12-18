
import logging

from django.conf import settings
from django.core.mail import EmailMessage
from django.core.validators import validate_email
from django.core.exceptions import ValidationError

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status

from .models import ContactMessage

logger = logging.getLogger(__name__)


@api_view(['POST'])
@permission_classes([AllowAny])
def submit_contact(request):

    name = str(request.data.get('name', '')).strip()
    email = str(request.data.get('email', '')).strip()
    subject = str(request.data.get('subject', '')).strip()
    message = str(request.data.get('message', '')).strip()

    # Validate required fields
    if not all([name, email, subject, message]):
        return Response(
            {'message': 'All fields are required.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Validate lengths
    if len(name) > 100 or len(subject) > 200 or len(message) > 5000:
        return Response(
            {'message': 'One or more fields exceed the allowed length.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Validate email
    try:
        validate_email(email)
    except ValidationError:
        return Response(
            {'message': 'Please enter a valid email address.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        # Save message in database
        contact = ContactMessage.objects.create(
            name=name,
            email=email,
            subject=subject,
            message=message
        )

        # Send email using EmailMessage
        email_message = EmailMessage(
            subject=f"Portfolio Contact: {subject}",
            body=f"""
New portfolio contact message.

Name: {name}
Email: {email}
Subject: {subject}

Message:
{message}
""",
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[settings.CONTACT_RECIPIENT_EMAIL],
            reply_to=[email],
        )

        email_message.send(fail_silently=False)

        return Response(
            {
                'message': 'Your message has been sent successfully!',
                'id': contact.id
            },
            status=status.HTTP_200_OK
        )

    except Exception:
        logger.exception("Portfolio contact form submission failed")

        return Response(
            {
                'message': 'Unable to send your message. Please try again later.'
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
