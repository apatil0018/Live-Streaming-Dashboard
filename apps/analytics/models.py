from django.db import models
from django.conf import settings
import uuid


class StreamMetric(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    stream = models.ForeignKey('streams.Stream', on_delete=models.CASCADE, related_name='metrics')
    viewer_count = models.PositiveIntegerField(default=0)
    chat_messages_per_min = models.FloatField(default=0)
    new_followers = models.PositiveIntegerField(default=0)
    bitrate_kbps = models.PositiveIntegerField(default=0)
    fps = models.FloatField(default=60.0)
    cpu_usage = models.FloatField(default=0)
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-recorded_at']

    def __str__(self):
        return f"{self.stream} @ {self.recorded_at:%H:%M}"


class Alert(models.Model):
    SEVERITY = [('info', 'Info'), ('warn', 'Warning'), ('critical', 'Critical')]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='alerts')
    stream = models.ForeignKey('streams.Stream', on_delete=models.CASCADE, null=True, blank=True)
    severity = models.CharField(max_length=10, choices=SEVERITY, default='info')
    title = models.CharField(max_length=200)
    message = models.TextField()
    acknowledged = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
