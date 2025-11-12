# todoapp/models.py
from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

# ===========================
# Task Model
# ===========================
class Task(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE) 
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)  # Added description
    completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    image = models.ImageField(upload_to='task_images/', blank=True, null=True)  # Optional image

    def __str__(self):
        return self.title

# ===========================
# Profile Model
# ===========================
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    avatar = models.ImageField(upload_to='avatars/', default='default.jpg')

    def __str__(self):
        return f"{self.user.username}'s profile"

# ===========================
# Signals to create/save Profile automatically
# ===========================
@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_profile(sender, instance, **kwargs):
     instance.profile.save()
