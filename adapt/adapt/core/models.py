from django.db import models
from django.contrib.auth.models import User


class Device(models.Model):
    device_id = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.device_id




class Incident(models.Model):

    THREAT_CHOICES = (
        (0, "SAFE"),
        (1, "WARNING"),
        (2, "DANGER"),
        (3, "CRITICAL"),
    )

    device = models.ForeignKey(Device, on_delete=models.CASCADE)
    bpm = models.IntegerField(null=True, blank=True)
    fall = models.BooleanField(default=False)
    sos = models.BooleanField(default=False)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    threat_level = models.IntegerField(choices=THREAT_CHOICES, default=0)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.device.device_id} - {self.get_threat_level_display()}"