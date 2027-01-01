from django.db import models
from django.contrib.auth.models import AbstractUser, UserManager as BaseUserManager
from phonenumber_field.modelfields import PhoneNumberField


class UserManager(BaseUserManager):
    # login is by email, so createsuperuser does not ask for a username
    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('username', email)
        return super().create_superuser(email=email, password=password, **extra_fields)


class User(AbstractUser):
    username = models.CharField(max_length=150, unique=False, null=True, blank=True)
    email = models.EmailField(unique=True)
    number = PhoneNumberField(region="MA", unique=True, null=True, blank=True)
    photo = models.ImageField(upload_to="users/", null=True, blank=True)
    boss = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='workers')
    # no role = no access to the crm endpoints until an admin gives one
    role = models.ForeignKey('company.Role', on_delete=models.RESTRICT, null=True, blank=True, related_name='users')

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    objects = UserManager()

    def __str__(self):
        return f"username: {self.username}, email: {self.email}, is_staff: {self.is_staff}, is_active: {self.is_active}, last_login: {self.last_login}, date_joined: {self.date_joined}"