from django.contrib import admin
from .models import Stream

@admin.register(Stream)
class StreamAdmin(admin.ModelAdmin):
    list_display = ['title', 'streamer', 'category', 'is_live', 'viewer_count', 'started_at']
    list_filter = ['is_live', 'category']
    list_editable = ['is_live']
