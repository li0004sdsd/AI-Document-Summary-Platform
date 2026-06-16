from django.db import models
from django.contrib.auth.models import User
from documents.models import Document


class Summary(models.Model):
    SUMMARY_TYPES = (
        ('standard', '标准总结'),
        ('detailed', '详细总结'),
        ('bullet', '要点总结'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='summaries')
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name='summaries')
    summary_type = models.CharField(max_length=20, choices=SUMMARY_TYPES, default='standard')
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'summary'
        ordering = ['-created_at']
        verbose_name = '文档总结'
        verbose_name_plural = verbose_name

    def __str__(self):
        return f'{self.document.title} - {self.get_summary_type_display()}'


class ChatMessage(models.Model):
    ROLE_CHOICES = (
        ('user', '用户'),
        ('assistant', 'AI助手'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='chat_messages')
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name='chat_messages')
    session_id = models.CharField(max_length=100, db_index=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'chat_message'
        ordering = ['created_at']
        verbose_name = '问答消息'
        verbose_name_plural = verbose_name

    def __str__(self):
        return f'{self.session_id} - {self.role}'
