from django.contrib import admin
from .models import Ticket, TicketReply

@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ['subject', 'submitter', 'status', 'priority', 'category', 'created_at']
    list_filter = ['status', 'priority', 'category']
    list_editable = ['status', 'priority']

@admin.register(TicketReply)
class TicketReplyAdmin(admin.ModelAdmin):
    list_display = ['ticket', 'author', 'is_staff_reply', 'created_at']
