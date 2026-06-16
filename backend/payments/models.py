from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class MembershipPlan(models.Model):
    PLAN_TYPES = (
        ('monthly', '月度会员'),
        ('yearly', '年度会员'),
        ('lifetime', '终身会员'),
    )

    name = models.CharField(max_length=100)
    plan_type = models.CharField(max_length=20, choices=PLAN_TYPES, unique=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    original_price = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    duration_days = models.IntegerField(default=30)
    description = models.TextField(blank=True, null=True)
    features = models.JSONField(default=list, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'membership_plan'
        ordering = ['price']
        verbose_name = '会员套餐'
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.name


class Order(models.Model):
    PAYMENT_METHODS = (
        ('wechat', '微信支付'),
        ('alipay', '支付宝'),
    )

    ORDER_STATUS = (
        ('pending', '待支付'),
        ('paid', '已支付'),
        ('failed', '支付失败'),
        ('refunded', '已退款'),
        ('cancelled', '已取消'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    plan = models.ForeignKey(MembershipPlan, on_delete=models.PROTECT, related_name='orders')
    order_no = models.CharField(max_length=64, unique=True)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHODS)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=ORDER_STATUS, default='pending')
    transaction_id = models.CharField(max_length=128, blank=True, null=True)
    paid_at = models.DateTimeField(blank=True, null=True)
    expire_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'payment_order'
        ordering = ['-created_at']
        verbose_name = '订单'
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.order_no


class PaymentRecord(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='payment_records')
    payment_method = models.CharField(max_length=20)
    transaction_id = models.CharField(max_length=128, blank=True, null=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20)
    raw_response = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'payment_record'
        verbose_name = '支付记录'
        verbose_name_plural = verbose_name

    def __str__(self):
        return f'{self.order.order_no} - {self.payment_method}'
