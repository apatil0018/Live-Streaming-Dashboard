from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'display_name', 'is_partner', 'follower_count', 'created_at']
    fieldsets = UserAdmin.fieldsets + (
        ('StreamDesk', {'fields': ('display_name', 'avatar_color', 'bio', 'stream_key', 'is_partner', 'follower_count')}),
    )
