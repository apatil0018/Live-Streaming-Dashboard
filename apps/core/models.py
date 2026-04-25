from django.db import models
from django.contrib.auth.models import AbstractUser
import uuid, secrets


class User(AbstractUser):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    display_name = models.CharField(max_length=100, blank=True)
    avatar_color = models.CharField(max_length=7, default='#9146ff')
    bio = models.TextField(blank=True)
    stream_key = models.CharField(max_length=64, unique=True, blank=True)
    is_partner = models.BooleanField(default=False)
    follower_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.stream_key:
            self.stream_key = secrets.token_hex(24)
        super().save(*args, **kwargs)

    def get_display_name(self):
        return self.display_name or self.username

    def get_initials(self):
        name = self.get_display_name()
        parts = name.split()
        return (parts[0][0] + parts[-1][0]).upper() if len(parts) >= 2 else name[:2].upper()

    def __str__(self):
        return self.get_display_name()
