from django.contrib import admin
from .models import StreamMetric, Alert

@admin.register(StreamMetric)
class StreamMetricAdmin(admin.ModelAdmin):
    list_display = ['stream', 'viewer_count', 'bitrate_kbps', 'fps', 'recorded_at']

@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    list_display = ['user', 'severity', 'title', 'acknowledged', 'created_at']
    list_editable = ['acknowledged']
