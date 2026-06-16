from rest_framework import serializers
from .models import MembershipPlan, Order


class MembershipPlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = MembershipPlan
        fields = ['id', 'name', 'plan_type', 'price', 'original_price',
                  'duration_days', 'description', 'features', 'is_active']


class OrderSerializer(serializers.ModelSerializer):
    plan_name = serializers.CharField(source='plan.name', read_only=True)
    payment_method_display = serializers.CharField(source='get_payment_method_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Order
        fields = ['id', 'order_no', 'plan', 'plan_name', 'payment_method',
                  'payment_method_display', 'amount', 'status', 'status_display',
                  'transaction_id', 'paid_at', 'created_at']
        read_only_fields = ['order_no', 'status', 'transaction_id', 'paid_at', 'created_at']


class CreateOrderSerializer(serializers.Serializer):
    plan_id = serializers.IntegerField()
    payment_method = serializers.ChoiceField(choices=['wechat', 'alipay'])
