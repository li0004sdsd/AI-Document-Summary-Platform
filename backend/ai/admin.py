from django.contrib import admin
from .models import Summary, ChatMessage


@admin.register(Summary)
class SummaryAdmin(admin.ModelAdmin):
    list_display = ['document', 'summary_type', 'user', 'created_at']
    list_filter = ['summary_type', 'created_at']
    search_fields = ['document__title', 'content']


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ['session_id', 'role', 'document', 'user', 'created_at']
    list_filter = ['role', 'created_at']
    search_fields = ['session_id', 'content']
