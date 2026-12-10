from django.contrib import admin

from .models import Vehicle


@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ['plate', 'brand', 'model', 'year', 'price_per_day', 'status']
    list_filter = ['status', 'fuel', 'transmission']
    search_fields = ['plate', 'brand', 'model']
