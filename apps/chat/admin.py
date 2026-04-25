from django.contrib import admin
from .models import ChatMessage

@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ['author', 'stream', 'content', 'created_at']
    search_fields = ['content', 'author__username']
