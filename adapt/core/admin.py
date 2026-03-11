from django.contrib import admin
from .models import Device, Incident , EmergencyContact


@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    list_display = ['device_id', 'created_at']


@admin.register(Incident)
class IncidentAdmin(admin.ModelAdmin):
    list_display = ['device', 'bpm','fall','sos', 'threat_level', 'timestamp']
    list_filter = ['threat_level']
    ordering = ['-timestamp']

@admin.register(EmergencyContact)
class EmergencyContactAdmin(admin.ModelAdmin):
    list_display = ['name', 'phone_number', 'relationship', 'user']
    list_filter = ['relationship', 'user']
    search_fields = ['name', 'phone_number', 'user__username']