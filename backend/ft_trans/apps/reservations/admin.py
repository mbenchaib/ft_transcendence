from django.contrib import admin

from .models import Note, Payment, Reservation, StatusChange


class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 0
    readonly_fields = ['paid_at']


class StatusChangeInline(admin.TabularInline):
    model = StatusChange
    extra = 0
    can_delete = False
    readonly_fields = ['from_status', 'to_status', 'changed_by', 'reason', 'changed_at']

    def has_add_permission(self, request, obj=None):
        return False


class NoteInline(admin.TabularInline):
    model = Note
    extra = 0
    readonly_fields = ['author', 'created_at']


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ['id', 'vehicle', 'start_date', 'end_date', 'total_price', 'status']
    list_filter = ['status']
    search_fields = ['vehicle__plate']
    inlines = [PaymentInline, NoteInline, StatusChangeInline]
