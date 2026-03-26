from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import Staff

@receiver(post_save, sender=User)
def create_or_update_staff_profile(sender, instance, created, **kwargs):
    """
    Signal to automatically create a staff profile when a user is created.
    If the user is a superuser, they are given ADMIN role by default.
    Otherwise, they are given CENTER_STAFF role by default.
    """
    if created:
        # Automatically create staff profile for new users
        if instance.is_superuser:
            role = 'ADMIN'
        else:
            role = 'CENTER_STAFF'
        
        Staff.objects.create(user=instance, role=role)
    else:
        # Update existing profile if needed
        if not hasattr(instance, 'staff_profile'):
            if instance.is_superuser:
                role = 'ADMIN'
            else:
                role = 'CENTER_STAFF'
            Staff.objects.create(user=instance, role=role)
