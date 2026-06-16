from django.db import models
from django.contrib.auth.models import User


class Document(models.Model):
    DOCUMENT_STATUS = (
        ('uploaded', '已上传'),
        ('parsing', '解析中'),
        ('parsed', '已解析'),
        ('failed', '解析失败'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='documents')
    title = models.CharField(max_length=255)
    file = models.FileField(upload_to='documents/%Y/%m/%d/')
    file_type = models.CharField(max_length=20, default='pdf')
    file_size = models.BigIntegerField(default=0)
    page_count = models.IntegerField(default=0)
    content = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=DOCUMENT_STATUS, default='uploaded')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'document'
        ordering = ['-created_at']
        verbose_name = '文档'
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.title
