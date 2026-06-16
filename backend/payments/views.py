from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
from .models import MembershipPlan, Order
from .serializers import (
    MembershipPlanSerializer, OrderSerializer, CreateOrderSerializer
)
from .services import payment_service


class MembershipPlanViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = MembershipPlan.objects.filter(is_active=True)
    serializer_class = MembershipPlanSerializer
    permission_classes = [permissions.AllowAny]


class OrderViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).order_by('-created_at')


class CreateOrderView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = CreateOrderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        plan_id = serializer.validated_data['plan_id']
        payment_method = serializer.validated_data['payment_method']

        result = payment_service.create_order(request.user, plan_id, payment_method)

        if not result['success']:
            return Response(
                {'error': result['error']},
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(result, status=status.HTTP_201_CREATED)


class OrderStatusView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, order_id):
        order = get_object_or_404(Order, id=order_id, user=request.user)
        result = payment_service.check_order_status(order.id)
        return Response(result)


class WeChatPayNotifyView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        from .services import WeChatPayService

        data = request.data.dict() if hasattr(request.data, 'dict') else request.data

        if not WeChatPayService.verify_notify(data):
            return Response({'return_code': 'FAIL', 'return_msg': '签名验证失败'}, status=400)

        order_no = data.get('out_trade_no')
        transaction_id = data.get('transaction_id')
        return_code = data.get('result_code')

        if return_code == 'SUCCESS' and order_no:
            try:
                order = Order.objects.get(order_no=order_no)
                payment_service.process_payment_success(order, transaction_id)
            except Order.DoesNotExist:
                pass

        return Response({'return_code': 'SUCCESS', 'return_msg': 'OK'})


class AliPayNotifyView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        from .services import AliPayService

        data = request.data.dict() if hasattr(request.data, 'dict') else request.data

        if not AliPayService.verify_notify(data):
            return Response('fail', status=400)

        order_no = data.get('out_trade_no')
        trade_no = data.get('trade_no')
        trade_status = data.get('trade_status')

        if trade_status in ['TRADE_SUCCESS', 'TRADE_FINISHED'] and order_no:
            try:
                order = Order.objects.get(order_no=order_no)
                payment_service.process_payment_success(order, trade_no)
            except Order.DoesNotExist:
                pass

        return Response('success')


class SimulatePaymentView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, order_id):
        order = get_object_or_404(Order, id=order_id, user=request.user)

        if order.status != 'pending':
            return Response(
                {'error': '订单状态不是待支付'},
                status=status.HTTP_400_BAD_REQUEST
            )

        result = payment_service.process_payment_success(
            order,
            transaction_id=f'sim_{order.order_no}'
        )

        return Response({
            'success': True,
            'message': '模拟支付成功',
            'order': OrderSerializer(order).data
        })
