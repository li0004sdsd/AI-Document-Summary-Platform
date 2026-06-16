from django.core.management.base import BaseCommand
from payments.models import MembershipPlan


class Command(BaseCommand):
    help = '初始化会员套餐数据'

    def handle(self, *args, **options):
        plans = [
            {
                'name': '月度会员',
                'plan_type': 'monthly',
                'price': 29.9,
                'original_price': 49.9,
                'duration_days': 30,
                'description': '按月订阅，畅享所有AI功能',
                'features': [
                    '无限次文档总结',
                    '无限次文档问答',
                    '支持50MB大文件',
                    '优先客服支持'
                ]
            },
            {
                'name': '年度会员',
                'plan_type': 'yearly',
                'price': 299,
                'original_price': 358.8,
                'duration_days': 365,
                'description': '按年订阅，立省59.8元',
                'features': [
                    '无限次文档总结',
                    '无限次文档问答',
                    '支持100MB大文件',
                    '优先客服支持',
                    '专属会员标识'
                ]
            },
            {
                'name': '终身会员',
                'plan_type': 'lifetime',
                'price': 999,
                'original_price': 1999,
                'duration_days': 36500,
                'description': '一次购买，终身享用',
                'features': [
                    '无限次文档总结',
                    '无限次文档问答',
                    '支持200MB大文件',
                    '专属客服支持',
                    '终身免费更新',
                    '专属会员标识'
                ]
            }
        ]

        for plan_data in plans:
            plan, created = MembershipPlan.objects.get_or_create(
                plan_type=plan_data['plan_type'],
                defaults=plan_data
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'创建套餐: {plan.name}'))
            else:
                self.stdout.write(self.style.WARNING(f'套餐已存在: {plan.name}'))

        self.stdout.write(self.style.SUCCESS('会员套餐初始化完成'))
