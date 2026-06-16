from django.contrib import admin
from .models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'is_vip', 'vip_expire_date', 'daily_usage_count', 'created_at']
    list_filter = ['is_vip', 'created_at']
    search_fields = ['user__username', 'user__email']
