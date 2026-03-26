from django.contrib import admin
from .models import Center, Staff, Appointment

@admin.register(Center)
class CenterAdmin(admin.ModelAdmin):
    list_display = ['name', 'state', 'contact_number', 'capacity', 'created_at']
    list_filter = ['state', 'created_at']
    search_fields = ['name', 'contact_number', 'address']

@admin.register(Staff)
class StaffAdmin(admin.ModelAdmin):
    list_display = ['user', 'role', 'center', 'phone', 'created_at']
    list_filter = ['role', 'center', 'created_at']
    search_fields = ['user__username', 'user__email', 'phone']

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ['user', 'center', 'appointment_date', 'status', 'created_at']
    list_filter = ['status', 'center', 'appointment_date', 'created_at']
    search_fields = ['user__username', 'user__email', 'center__name', 'notes']
    date_hierarchy = 'appointment_date'
