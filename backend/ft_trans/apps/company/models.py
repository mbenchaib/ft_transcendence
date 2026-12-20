from django.contrib.postgres.fields import ArrayField
from django.core.exceptions import ValidationError
from django.db import models

from .roles import PERMISSIONS


# a named set of permission codes. Every staff account has at most one role
class Role(models.Model):
    # stable identifier for the default roles ("admin", "agent"...); empty for custom roles
    key = models.SlugField(max_length=30, blank=True)
    name = models.CharField(max_length=50, unique=True)
    permissions = ArrayField(models.CharField(max_length=50), default=list, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['key'], condition=~models.Q(key=''), name='unique_role_key'),
        ]

    def clean(self):
        unknown = set(self.permissions) - set(PERMISSIONS)
        if unknown:
            raise ValidationError({'permissions': f"Unknown permission codes: {', '.join(sorted(unknown))}"})

    def __str__(self):
        return self.name


# the rental company's settings: exactly one row, enforced by the database
class CompanySettings(models.Model):
    id = models.PositiveSmallIntegerField(primary_key=True, default=1, editable=False)
    name = models.CharField(max_length=150, default='My rental company')
    currency = models.CharField(max_length=3, default='MAD', help_text='ISO 4217 code, e.g. MAD, EUR, USD.')
    tax_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text='Percent.')
    default_bond = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    rental_terms = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = 'company settings'
        constraints = [models.CheckConstraint(condition=models.Q(id=1), name='single_company_settings_row')]

    @classmethod
    def load(cls):
        settings, _ = cls.objects.get_or_create(pk=1)
        return settings

    def __str__(self):
        return self.name
