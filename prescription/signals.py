from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import *

@receiver(post_save, sender=User)
def create_or_update_doctor_profile(sender, instance, created, **kwargs):
    if created:
        DoctorProfile.objects.create(user=instance)
    else:
        # ensure profile exists on update
        DoctorProfile.objects.get_or_create(user=instance)
