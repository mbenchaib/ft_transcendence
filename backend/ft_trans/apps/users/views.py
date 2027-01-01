from django.contrib.auth import authenticate, login, logout
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from rest_framework import status
from rest_framework.authentication import SessionAuthentication
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from .serializers import UserSerializer

# 1. CSRF INITIALIZER — Frontend calls this ONCE on page load
@ensure_csrf_cookie
@api_view(['GET'])
@authentication_classes([SessionAuthentication])
@permission_classes([AllowAny])
def get_csrf(request):
    return JsonResponse({"message": "CSRF cookie set."})

# 2. REGISTER VIEW
@csrf_protect
@api_view(['POST'])
@authentication_classes([SessionAuthentication])
@permission_classes([AllowAny])
def register(request):
    serializer = UserSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = serializer.save(is_staff=True)
    return Response(
        {"message": "User registered successfully.", "user_id": user.id},
        status=status.HTTP_201_CREATED,
    )

# 3. LOGIN VIEW
@csrf_protect
@api_view(['POST'])
@authentication_classes([SessionAuthentication])
@permission_classes([AllowAny])
def login_view(request):
    email = request.data.get('email')
    email = email.strip().lower() if isinstance(email, str) else None
    password = request.data.get('password')
    remember = request.data.get('remember')

    if not email or not password or remember is None:
        return JsonResponse({"error": "All fields are required."}, status=400)

    user = authenticate(request, username=email, password=password)

    if user is None:
        return JsonResponse({"error": "Invalid email or password."}, status=401)

    login(request, user)

    if remember == False:
        request.session.set_expiry(0)

    role = "employee"
    if user.is_staff == True:
        role = "owner"
    return Response({
        "message": "Logged in successfully.",
        "user": {
            "id": user.id,
            "first_name": user.first_name,
            "email": user.email,
            "role": role,
        }
    })


# 4. LOGOUT VIEW
@csrf_protect
@api_view(['POST'])
@authentication_classes([SessionAuthentication])
@permission_classes([IsAuthenticated])
def logout_view(request):
    logout(request)
    return JsonResponse({"message": "Logged out successfully."})
