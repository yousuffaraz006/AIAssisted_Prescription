from django.contrib.auth.models import User
from django.db import models

# Create your models here.
class AudioRecord(models.Model):
    audio_file = models.FileField(upload_to='audio/')
    transcript = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

class Prescription(models.Model):
    json_data = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)

class DoctorProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='doctor_profile')
    registration_number = models.CharField(max_length=120, blank=True, null=True)
    clinic_name = models.CharField(max_length=255, blank=True, null=True)
    clinic_address = models.TextField(blank=True, null=True)
    signature = models.ImageField(upload_to="signatures/", blank=True, null=True)

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} - DoctorProfile"