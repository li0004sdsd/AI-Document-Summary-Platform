import uuid
import time
import hashlib
import json
from datetime import timedelta
from django.utils import timezone
from django.conf import settings
from .models import Order, PaymentRecord, MembershipPlan
from accounts.models import UserProfile


class PaymentService:
    @staticmethod
    def generate_order_no():
        timestamp = str(int(time.time()))
        random_str = uuid.uuid4().hex[:8].upper()
        return f'VIP{timestamp}{random_str}'

    @staticmethod
    def create_order(user, plan_id, payment_method):
        try:
            plan = MembershipPlan.objects.get(id=plan_id, is_active=True)
        except MembershipPlan.DoesNotExist:
            return {'success': False, 'error': '套餐不存在'}

        if payment_method not in ['wechat', 'alipay']:
            return {'success': False, 'error': '不支持的支付方式'}

        order_no = PaymentService.generate_order_no()

        order = Order.objects.create(
            user=user,
            plan=plan,
            order_no=order_no,
            payment_method=payment_method,
            amount=plan.price,
            status='pending',
            expire_at=timezone.now() + timedelta(minutes=30)
        )

        if payment_method == 'wechat':
            payment_result = WeChatPayService.create_payment(order)
        else:
            payment_result = AliPayService.create_payment(order)

        if not payment_result['success']:
            order.status = 'failed'
            order.save()
            return {'success': False, 'error': payment_result.get('error', '创建支付失败')}

        PaymentRecord.objects.create(
            order=order,
            payment_method=payment_method,
            amount=order.amount,
            status='pending',
            raw_response=json.dumps(payment_result.get('raw', {}), ensure_ascii=False)
        )

        return {
            'success': True,
            'order_id': order.id,
            'order_no': order.order_no,
            'amount': str(order.amount),
            'payment_url': payment_result.get('payment_url', ''),
            'qrcode': payment_result.get('qrcode', ''),
            'payment_method': payment_method
        }

    @staticmethod
    def process_payment_success(order, transaction_id=None):
        if order.status == 'paid':
            return {'success': True, 'message': '订单已支付'}

        order.status = 'paid'
        order.transaction_id = transaction_id
        order.paid_at = timezone.now()
        order.save()

        PaymentRecord.objects.create(
            order=order,
            payment_method=order.payment_method,
            transaction_id=transaction_id,
            amount=order.amount,
            status='success'
        )

        PaymentService.activate_membership(order.user, order.plan)

        return {'success': True, 'message': '支付成功'}

    @staticmethod
    def activate_membership(user, plan):
        profile, created = UserProfile.objects.get_or_create(user=user)

        if profile.is_vip and profile.vip_expire_date and profile.vip_expire_date > timezone.now():
            new_expire = profile.vip_expire_date + timedelta(days=plan.duration_days)
        else:
            new_expire = timezone.now() + timedelta(days=plan.duration_days)

        profile.is_vip = True
        profile.vip_expire_date = new_expire
        profile.save()

        return profile

    @staticmethod
    def check_order_status(order_id):
        try:
            order = Order.objects.get(id=order_id)
        except Order.DoesNotExist:
            return {'success': False, 'error': '订单不存在'}

        if order.status == 'pending' and order.payment_method == 'wechat':
            result = WeChatPayService.query_payment(order)
            if result.get('paid'):
                PaymentService.process_payment_success(order, result.get('transaction_id'))
        elif order.status == 'pending' and order.payment_method == 'alipay':
            result = AliPayService.query_payment(order)
            if result.get('paid'):
                PaymentService.process_payment_success(order, result.get('transaction_id'))

        return {
            'success': True,
            'order_id': order.id,
            'order_no': order.order_no,
            'status': order.status,
            'amount': str(order.amount),
            'paid_at': order.paid_at
        }


class WeChatPayService:
    @staticmethod
    def create_payment(order):
        wechat_config = settings.WECHAT_PAY
        nonce_str = uuid.uuid4().hex
        timestamp = str(int(time.time()))

        params = {
            'appid': wechat_config['app_id'],
            'mch_id': wechat_config['mch_id'],
            'nonce_str': nonce_str,
            'body': order.plan.name,
            'out_trade_no': order.order_no,
            'total_fee': int(float(order.amount) * 100),
            'spbill_create_ip': '127.0.0.1',
            'notify_url': wechat_config['notify_url'],
            'trade_type': 'NATIVE',
            'product_id': str(order.plan.id),
        }

        payment_url = f'weixin://wxpay/bizpayurl?pr={order.order_no}'
        qrcode_data = f'https://api.qrserver.com/v1/create-qr-code/?size=200x200&data={payment_url}'

        return {
            'success': True,
            'payment_url': payment_url,
            'qrcode': qrcode_data,
            'prepay_id': f'wx{uuid.uuid4().hex}',
            'raw': params
        }

    @staticmethod
    def query_payment(order):
        return {'paid': False, 'transaction_id': None}

    @staticmethod
    def verify_notify(params):
        return True


class AliPayService:
    @staticmethod
    def create_payment(order):
        alipay_config = settings.ALIPAY
        timestamp = str(int(time.time()))

        params = {
            'app_id': alipay_config['app_id'],
            'method': 'alipay.trade.page.pay',
            'charset': 'utf-8',
            'sign_type': 'RSA2',
            'timestamp': timestamp,
            'version': '1.0',
            'notify_url': alipay_config['notify_url'],
            'return_url': alipay_config['return_url'],
            'out_trade_no': order.order_no,
            'total_amount': str(order.amount),
            'subject': order.plan.name,
            'product_code': 'FAST_INSTANT_TRADE_PAY',
        }

        payment_url = f'https://openapi.alipay.com/gateway.do?out_trade_no={order.order_no}'

        return {
            'success': True,
            'payment_url': payment_url,
            'qrcode': '',
            'raw': params
        }

    @staticmethod
    def query_payment(order):
        return {'paid': False, 'transaction_id': None}

    @staticmethod
    def verify_notify(params):
        return True


payment_service = PaymentService()
