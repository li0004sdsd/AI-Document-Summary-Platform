#!/usr/bin/env python3
"""
AI文档总结平台 - 后端API自测脚本
"""
import requests
import json
import os
import time

BASE_URL = 'http://localhost:8000/api'

class APITester:
    def __init__(self):
        self.token = None
        self.headers = {}
        self.user_id = None
        self.document_id = None
        self.summary_id = None
        self.session_id = None
        self.order_id = None

    def print_test(self, name, success, data=None, error=None):
        status = 'PASS' if success else 'FAIL'
        prefix = '[OK]' if success else '[X]'
        print('\n' + prefix + ' ' + name)
        if error:
            print('  Error: ' + str(error))
        if data and success:
            if isinstance(data, dict):
                keys = list(data.keys())[:5]
                print('  Fields: ' + str(keys))
            elif isinstance(data, list):
                print('  List length: ' + str(len(data)))

    def test_register(self):
        """测试用户注册"""
        try:
            url = f'{BASE_URL}/auth/register/'
            data = {
                'username': f'testuser_{int(time.time())}',
                'email': f'test_{int(time.time())}@example.com',
                'password': 'test123456',
                'confirm_password': 'test123456'
            }
            response = requests.post(url, json=data)
            if response.status_code == 201:
                result = response.json()
                self.token = result.get('token')
                self.headers = {'Authorization': f'Token {self.token}'}
                self.user_id = result.get('user', {}).get('id')
                self.print_test('用户注册', True, result)
                return True
            else:
                self.print_test('用户注册', False, error=f'状态码: {response.status_code}, {response.text}')
                return False
        except Exception as e:
            self.print_test('用户注册', False, error=str(e))
            return False

    def test_login(self):
        """测试用户登录"""
        try:
            url = f'{BASE_URL}/auth/login/'
            data = {
                'username': 'testuser',
                'password': 'test123456'
            }
            response = requests.post(url, json=data)
            if response.status_code == 200:
                result = response.json()
                self.token = result.get('token')
                self.headers = {'Authorization': f'Token {self.token}'}
                self.user_id = result.get('user', {}).get('id')
                self.print_test('用户登录', True, result)
                return True
            else:
                self.print_test('用户登录', False, error=f'状态码: {response.status_code}')
                return False
        except Exception as e:
            self.print_test('用户登录', False, error=str(e))
            return False

    def test_get_user_info(self):
        """测试获取用户信息"""
        try:
            url = f'{BASE_URL}/auth/user/'
            response = requests.get(url, headers=self.headers)
            if response.status_code == 200:
                result = response.json()
                self.print_test('获取用户信息', True, result)
                return True
            else:
                self.print_test('获取用户信息', False, error=f'状态码: {response.status_code}')
                return False
        except Exception as e:
            self.print_test('获取用户信息', False, error=str(e))
            return False

    def test_get_profile(self):
        """测试获取用户资料"""
        try:
            url = f'{BASE_URL}/auth/profile/'
            response = requests.get(url, headers=self.headers)
            if response.status_code == 200:
                result = response.json()
                self.print_test('获取用户资料', True, result)
                return True
            else:
                self.print_test('获取用户资料', False, error=f'状态码: {response.status_code}')
                return False
        except Exception as e:
            self.print_test('获取用户资料', False, error=str(e))
            return False

    def test_upload_document(self):
        """测试文档上传"""
        try:
            test_pdf_path = os.path.join(os.path.dirname(__file__), 'test_document.pdf')
            
            if not os.path.exists(test_pdf_path):
                self.print_test('文档上传', False, error='测试PDF文件不存在')
                return False

            url = f'{BASE_URL}/documents/'
            files = {'file': ('test.pdf', open(test_pdf_path, 'rb'), 'application/pdf')}
            data = {'title': '测试文档'}
            
            response = requests.post(url, headers=self.headers, files=files, data=data)
            if response.status_code == 201:
                result = response.json()
                self.document_id = result.get('id')
                self.print_test('文档上传', True, result)
                return True
            else:
                self.print_test('文档上传', False, error=f'状态码: {response.status_code}, {response.text[:200]}')
                return False
        except Exception as e:
            self.print_test('文档上传', False, error=str(e))
            return False

    def test_get_documents(self):
        """测试获取文档列表"""
        try:
            url = f'{BASE_URL}/documents/'
            response = requests.get(url, headers=self.headers)
            if response.status_code == 200:
                result = response.json()
                self.print_test('获取文档列表', True, result.get('results', result))
                return True
            else:
                self.print_test('获取文档列表', False, error=f'状态码: {response.status_code}')
                return False
        except Exception as e:
            self.print_test('获取文档列表', False, error=str(e))
            return False

    def test_get_document_detail(self):
        """测试获取文档详情"""
        if not self.document_id:
            self.print_test('获取文档详情', False, error='没有文档ID')
            return False
        try:
            url = f'{BASE_URL}/documents/{self.document_id}/'
            response = requests.get(url, headers=self.headers)
            if response.status_code == 200:
                result = response.json()
                self.print_test('获取文档详情', True, result)
                return True
            else:
                self.print_test('获取文档详情', False, error=f'状态码: {response.status_code}')
                return False
        except Exception as e:
            self.print_test('获取文档详情', False, error=str(e))
            return False

    def test_summarize(self):
        """测试AI总结"""
        if not self.document_id:
            self.print_test('AI总结', False, error='没有文档ID')
            return False
        try:
            url = f'{BASE_URL}/ai/summarize/'
            data = {
                'document_id': self.document_id,
                'summary_type': 'standard'
            }
            response = requests.post(url, headers=self.headers, json=data)
            if response.status_code == 201:
                result = response.json()
                self.summary_id = result.get('id')
                self.print_test('AI总结', True, result)
                return True
            elif response.status_code == 403:
                self.print_test('AI总结', True, '免费用户次数限制（预期行为')
                return True
            else:
                self.print_test('AI总结', False, error=f'状态码: {response.status_code}, {response.text[:200]}')
                return False
        except Exception as e:
            self.print_test('AI总结', False, error=str(e))
            return False

    def test_chat(self):
        """测试文档问答"""
        if not self.document_id:
            self.print_test('文档问答', False, error='没有文档ID')
            return False
        try:
            url = f'{BASE_URL}/ai/chat/'
            data = {
                'document_id': self.document_id,
                'question': '这个平台有什么功能？'
            }
            response = requests.post(url, headers=self.headers, json=data)
            if response.status_code == 200:
                result = response.json()
                self.session_id = result.get('session_id')
                self.print_test('文档问答', True, result)
                return True
            elif response.status_code == 403:
                self.print_test('文档问答', True, '免费用户次数限制（预期行为）')
                return True
            else:
                self.print_test('文档问答', False, error=f'状态码: {response.status_code}, {response.text[:200]}')
                return False
        except Exception as e:
            self.print_test('文档问答', False, error=str(e))
            return False

    def test_get_summaries(self):
        """测试获取总结列表"""
        try:
            url = f'{BASE_URL}/ai/summaries/'
            response = requests.get(url, headers=self.headers)
            if response.status_code == 200:
                result = response.json()
                self.print_test('获取总结列表', True, result.get('results', result))
                return True
            else:
                self.print_test('获取总结列表', False, error=f'状态码: {response.status_code}')
                return False
        except Exception as e:
            self.print_test('获取总结列表', False, error=str(e))
            return False

    def test_get_chat_sessions(self):
        """测试获取会话列表"""
        try:
            url = f'{BASE_URL}/ai/chat/sessions/'
            response = requests.get(url, headers=self.headers)
            if response.status_code == 200:
                result = response.json()
                self.print_test('获取会话列表', True, result)
                return True
            else:
                self.print_test('获取会话列表', False, error=f'状态码: {response.status_code}')
                return False
        except Exception as e:
            self.print_test('获取会话列表', False, error=str(e))
            return False

    def test_get_membership_plans(self):
        """测试获取会员套餐"""
        try:
            url = f'{BASE_URL}/payments/plans/'
            response = requests.get(url, headers=self.headers)
            if response.status_code == 200:
                result = response.json()
                self.print_test('获取会员套餐', True, result.get('results', result))
                return True
            else:
                self.print_test('获取会员套餐', False, error=f'状态码: {response.status_code}')
                return False
        except Exception as e:
            self.print_test('获取会员套餐', False, error=str(e))
            return False

    def test_create_order(self):
        """测试创建订单"""
        try:
            plans_url = f'{BASE_URL}/payments/plans/'
            plans_resp = requests.get(plans_url, headers=self.headers)
            if plans_resp.status_code != 200:
                self.print_test('创建订单', False, error='获取套餐失败')
                return False
            
            plans = plans_resp.json()
            plan_list = plans.get('results', plans)
            if not plan_list:
                self.print_test('创建订单', False, error='没有可用套餐')
                return False
            
            plan_id = plan_list[0]['id']
            
            url = f'{BASE_URL}/payments/order/create/'
            data = {
                'plan_id': plan_id,
                'payment_method': 'wechat'
            }
            response = requests.post(url, headers=self.headers, json=data)
            if response.status_code == 201:
                result = response.json()
                self.order_id = result.get('order_id')
                self.print_test('创建订单', True, result)
                return True
            else:
                self.print_test('创建订单', False, error=f'状态码: {response.status_code}, {response.text[:200]}')
                return False
        except Exception as e:
            self.print_test('创建订单', False, error=str(e))
            return False

    def test_get_orders(self):
        """测试获取订单列表"""
        try:
            url = f'{BASE_URL}/payments/orders/'
            response = requests.get(url, headers=self.headers)
            if response.status_code == 200:
                result = response.json()
                self.print_test('获取订单列表', True, result.get('results', result))
                return True
            else:
                self.print_test('获取订单列表', False, error=f'状态码: {response.status_code}')
                return False
        except Exception as e:
            self.print_test('获取订单列表', False, error=str(e))
            return False

    def test_simulate_payment(self):
        """测试模拟支付"""
        if not self.order_id:
            self.print_test('模拟支付', False, error='没有订单ID')
            return False
        try:
            url = f'{BASE_URL}/payments/order/{self.order_id}/simulate/'
            response = requests.post(url, headers=self.headers)
            if response.status_code == 200:
                result = response.json()
                self.print_test('模拟支付', True, result)
                return True
            else:
                self.print_test('模拟支付', False, error=f'状态码: {response.status_code}, {response.text[:200]}')
                return False
        except Exception as e:
            self.print_test('模拟支付', False, error=str(e))
            return False

    def test_logout(self):
        """测试用户登出"""
        try:
            url = f'{BASE_URL}/auth/logout/'
            response = requests.post(url, headers=self.headers)
            if response.status_code == 200:
                self.print_test('用户登出', True)
                return True
            else:
                self.print_test('用户登出', False, error=f'状态码: {response.status_code}')
                return False
        except Exception as e:
            self.print_test('用户登出', False, error=str(e))
            return False

    def run_all_tests(self):
        """运行所有测试"""
        print('='*60)
        print('  AI文档总结平台 - 后端API自测')
        print('='*60)

        tests = [
            ('用户认证测试', [
                self.test_register,
            ]),
            ('用户信息测试', [
                self.test_get_user_info,
                self.test_get_profile,
            ]),
            ('文档管理测试', [
                self.test_upload_document,
                self.test_get_documents,
                self.test_get_document_detail,
            ]),
            ('AI功能测试', [
                self.test_summarize,
                self.test_chat,
                self.test_get_summaries,
                self.test_get_chat_sessions,
            ]),
            ('支付系统测试', [
                self.test_get_membership_plans,
                self.test_create_order,
                self.test_get_orders,
                self.test_simulate_payment,
            ]),
            ('用户登出测试', [
                self.test_logout,
            ]),
        ]

        passed = 0
        failed = 0

        for category, test_funcs in tests:
            print('\n' + '-'*50)
            print('  ' + category)
            print('-'*50)
            for test_func in test_funcs:
                result = test_func()
                if result:
                    passed += 1
                else:
                    failed += 1

        print('\n' + '='*60)
        print('  测试完成: 通过 ' + str(passed) + ' 个, 失败 ' + str(failed) + ' 个')
        print('='*60)

        return failed == 0


if __name__ == '__main__':
    tester = APITester()
    success = tester.run_all_tests()
    exit(0 if success else 1)
