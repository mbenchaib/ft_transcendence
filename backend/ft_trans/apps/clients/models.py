from django.db import models
from phonenumber_field.modelfields import PhoneNumberField

def normalize(val):
    return ''.join(val.split()).upper()

class Client(models.Model):
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    email = models.EmailField(unique=True, max_length=254)

    phone = PhoneNumberField(region="MA", unique=True)

    driver_licence = models.CharField(unique=True, max_length=100)

    created_at = models.DateTimeField(auto_now_add=True)

    lacart = models.CharField(max_length=50, unique=True, null=True, blank=True)

    passport = models.CharField(max_length=50, unique=True, null=True, blank=True)

    owner = models.ForeignKey("users.User", related_name="clients", on_delete=models.CASCADE)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=(
                    (models.Q(lacart__isnull=False) & ~models.Q(lacart=""))
                    | (models.Q(passport__isnull=False) & ~models.Q(passport=""))
                ),
                name="client_requires_lacart_or_passport",
            ),
        ]

    def save(self, *args, **kwargs):
        for field in ("driver_licence", "lacart", "passport"):
            value = getattr(self, field)
            if field in ("lacart", "passport"):
                setattr(self, field, normalize(value) or None if value else None)
            elif value:
                setattr(self, field, normalize(value))

        super().save(*args, **kwargs)