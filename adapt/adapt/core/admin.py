from django.contrib import admin
from .models import Device, Incident


@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    list_display = ['device_id', 'created_at']


@admin.register(Incident)
class IncidentAdmin(admin.ModelAdmin):
    list_display = ['device', 'bpm', 'threat_level', 'timestamp']
    list_filter = ['threat_level']
    ordering = ['-timestamp']