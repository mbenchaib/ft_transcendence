# custom models
from django.contrib.auth.models import AbstractUser
from django.db import models
from .models import User

# response tools
from django.http import JsonResponse
from rest_framework.response import Response

# auth and perm tools
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import IsAuthenticated, AllowAny, IsAdminUser
from django.contrib.auth import authenticate, login, logout

# api decorators
from rest_framework.decorators import api_view, permission_classes, authentication_classes
from django.views.decorators.csrf import ensure_csrf_cookie, csrf_protect
from rest_framework.views import APIView

# exeptions
from django.db import IntegrityError

# Django
from django.conf import settings
from rest_framework import serializers, status

# custom token generator
from django.contrib.auth.tokens import PasswordResetTokenGenerator

# email tools
from django.core.mail import send_mail
from urllib.parse import urlencode

# Python
import os
import json

