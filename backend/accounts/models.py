from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone = models.CharField(max_length=20, blank=True, null=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    is_vip = models.BooleanField(default=False)
    vip_expire_date = models.DateTimeField(blank=True, null=True)
    daily_usage_count = models.IntegerField(default=0)
    last_usage_date = models.DateField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'user_profile'
        verbose_name = '用户资料'
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.user.username

    def check_vip_status(self):
        if self.vip_expire_date and self.vip_expire_date > timezone.now():
            if not self.is_vip:
                self.is_vip = True
                self.save()
            return True
        else:
            if self.is_vip:
                self.is_vip = False
                self.save()
            return False

    def can_use_ai(self):
        from django.conf import settings
        if self.check_vip_status():
            return True
        today = timezone.now().date()
        if self.last_usage_date != today:
            self.daily_usage_count = 0
            self.last_usage_date = today
            self.save()
        return self.daily_usage_count < settings.FREE_DAILY_LIMIT

    def increment_usage(self):
        today = timezone.now().date()
        if self.last_usage_date != today:
            self.daily_usage_count = 0
            self.last_usage_date = today
        self.daily_usage_count += 1
        self.save()
