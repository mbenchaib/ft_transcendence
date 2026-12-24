from django.urls import path

from .profile import UserAccountView


urlpatterns = [
    path('', UserAccountView.as_view(), name='profile-account'),
]
