from django.contrib import admin

from .models import Payment, Reservation


class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 0
    readonly_fields = ['paid_at']


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ['id', 'vehicle', 'start_date', 'end_date', 'total_price', 'status']
    list_filter = ['status']
    search_fields = ['vehicle__plate']
    inlines = [PaymentInline]
