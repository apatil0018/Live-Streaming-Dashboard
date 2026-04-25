from django.db import models
from django.conf import settings
import uuid


CATEGORY_CHOICES = [
    ('gaming', 'Gaming'), ('irl', 'IRL'), ('music', 'Music'),
    ('creative', 'Creative'), ('tech', 'Science & Technology'),
    ('sports', 'Sports'), ('talk', 'Talk Shows'), ('other', 'Other'),
]


class Stream(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    streamer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='streams')
    title = models.CharField(max_length=200)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='gaming')
    tags = models.CharField(max_length=300, blank=True, help_text='Comma-separated')
    is_live = models.BooleanField(default=False)
    viewer_count = models.PositiveIntegerField(default=0)
    peak_viewers = models.PositiveIntegerField(default=0)
    duration_seconds = models.PositiveIntegerField(default=0)
    thumbnail = models.ImageField(upload_to='thumbnails/', blank=True, null=True)
    stream_url = models.URLField(blank=True)
    started_at = models.DateTimeField(auto_now_add=True)
    ended_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-started_at']

    def __str__(self):
        return f"{self.streamer} — {self.title}"

    def tag_list(self):
        return [t.strip() for t in self.tags.split(',') if t.strip()]

    def duration_fmt(self):
        h, rem = divmod(self.duration_seconds, 3600)
        m, s = divmod(rem, 60)
        return f"{h:02d}:{m:02d}:{s:02d}"
