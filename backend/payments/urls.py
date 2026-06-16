from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    MembershipPlanViewSet, OrderViewSet, CreateOrderView,
    OrderStatusView, WeChatPayNotifyView, AliPayNotifyView,
    SimulatePaymentView
)

router = DefaultRouter()
router.register(r'plans', MembershipPlanViewSet, basename='membership-plan')
router.register(r'orders', OrderViewSet, basename='order')

urlpatterns = [
    path('', include(router.urls)),
    path('order/create/', CreateOrderView.as_view(), name='create-order'),
    path('order/<int:order_id>/status/', OrderStatusView.as_view(), name='order-status'),
    path('order/<int:order_id>/simulate/', SimulatePaymentView.as_view(), name='simulate-payment'),
    path('wechat/notify/', WeChatPayNotifyView.as_view(), name='wechat-notify'),
    path('alipay/notify/', AliPayNotifyView.as_view(), name='alipay-notify'),
]
