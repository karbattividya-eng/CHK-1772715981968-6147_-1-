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
    

class EmergencyContact(models.Model):
    RELATIONSHIP_CHOICES = [
        ('parent', 'Parent'),
        ('sibling', 'Sibling'),
        ('spouse', 'Spouse'),
        ('friend', 'Friend'),
        ('doctor', 'Doctor'),
        ('other', 'Other'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='emergency_contacts')
    name = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=20)
    relationship = models.CharField(max_length=20, choices=RELATIONSHIP_CHOICES, blank=True, default='other')

    def __str__(self):
        return f"{self.name} ({self.phone_number}) - {self.user.username}"
