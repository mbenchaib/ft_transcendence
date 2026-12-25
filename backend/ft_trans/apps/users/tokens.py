from urllib.parse import urlencode
from django.conf import settings
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from rest_framework.decorators import api_view, authentication_classes, permission_classes, throttle_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth.password_validation import validate_password
from .models import User
import threading
import logging

logger = logging.getLogger(__name__)

def send_reset_email(user_email, reset_url):
    try:
        send_mail(
            subject="Reset your password",
            message=f"Reset your password:\n{reset_url}",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user_email],
            fail_silently=False,
        )
    except Exception:
        logger.exception("Failed to send password reset email")

class AccountTokenGenerator(PasswordResetTokenGenerator):
    def __init__(self, purpose):
        self.purpose = purpose
        super().__init__()

    def _make_hash_value(self, user, timestamp):
        return (
            f"{self.purpose}"
            f"{user.pk}"
            f"{user.password}"
            f"{timestamp}"
            f"{user.email}"
        )

password_reset_tokens = AccountTokenGenerator("password_reset")
email_verification_tokens = AccountTokenGenerator("email_verification")

@api_view(['POST'])
@authentication_classes([])
@permission_classes([AllowAny])
def pass_reset(request):
    email = request.data.get('email')
    email = email.strip().lower() if isinstance(email, str) else None

    if not email:
        return Response(
            {"error": "Email is required."},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        user = User.objects.get(email__iexact=email)
    except  Exception:
        return Response({"message": ("If an account exists with this email, a reset link has been sent.")},status=status.HTTP_200_OK)

    if user.is_active:
        uid = user.pk
        token = password_reset_tokens.make_token(user)

        params = urlencode({
            "uid": uid,
            "token": token,
        })

        reset_url = (
            f"{settings.PASSWORD_RESET_FRONTEND_URL}?{params}"
        )

        threading.Thread(
            target=send_reset_email,
            args=(user.email, reset_url),
            daemon=True,
        ).start()

    return Response(
        {
            "message": (
                "If an account exists with this email, a reset link has been sent."
            )
        },
        status=status.HTTP_200_OK
    )

@api_view(['POST'])
@authentication_classes([])
@permission_classes([AllowAny])
def rest_confirm(request):
    uid = request.data.get("uid")
    token = request.data.get("token")
    password = request.data.get("password")

    if not uid or not token or not password:
        return Response(
            {"error": "Invalid reset link."},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        user = User.objects.get(pk=uid)
    except Exception:
        return Response(
            {"error": "Invalid reset link."},
            status=status.HTTP_400_BAD_REQUEST
        )

    if not user.is_active or not password_reset_tokens.check_token(user, token):
        return Response(
            {"error": "Invalid or expired reset link."},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        validate_password(password, user)
    except ValidationError as exc:
        return Response(
            {"password": exc.messages},
            status=status.HTTP_400_BAD_REQUEST,
        )
    
    user.set_password(password)
    user.save(update_fields=["password"])

    return Response(
        {"message": "Password reset successfully."},
        status=status.HTTP_200_OK
    )
