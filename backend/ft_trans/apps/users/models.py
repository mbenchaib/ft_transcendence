from django.db import models
from django.contrib.auth.models import AbstractUser
from phonenumber_field.modelfields import PhoneNumberField


class User(AbstractUser):
    username = models.CharField(max_length=150, unique=False, null=True, blank=True)
    email = models.EmailField(unique=True)
    number = PhoneNumberField(region="MA", unique=True, null=True, blank=True)
    photo = models.ImageField(upload_to="users/", null=True, blank=True)
    boss = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='workers')

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    def __str__(self):
        return f"username: {self.username}, email: {self.email}, is_staff: {self.is_staff}, is_active: {self.is_active}, last_login: {self.last_login}, date_joined: {self.date_joined}"