import requests
import json
from django.conf import settings


class DeepSeekService:
    def __init__(self):
        self.api_key = settings.DEEPSEEK_API_KEY
        self.api_url = settings.DEEPSEEK_API_URL
        self.model = settings.DEEPSEEK_MODEL

    def _make_request(self, messages, max_tokens=2000, temperature=0.7):
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {self.api_key}'
        }

        data = {
            'model': self.model,
            'messages': messages,
            'max_tokens': max_tokens,
            'temperature': temperature,
        }

        try:
            response = requests.post(
                self.api_url,
                headers=headers,
                json=data,
                timeout=120
            )
            response.raise_for_status()
            result = response.json()
            return {
                'success': True,
                'content': result['choices'][0]['message']['content'],
                'usage': result.get('usage', {})
            }
        except requests.exceptions.RequestException as e:
            return {
                'success': False,
                'error': str(e),
                'content': ''
            }
        except (KeyError, IndexError) as e:
            return {
                'success': False,
                'error': f'API响应解析错误: {str(e)}',
                'content': ''
            }

    def summarize_document(self, document_content, summary_type='standard'):
        type_prompts = {
            'standard': '请对以下文档内容进行简明扼要的总结，突出核心要点和重要信息。',
            'detailed': '请对以下文档内容进行详细总结，分段落阐述文档的主要内容、观点和结论。',
            'bullet': '请以要点列表的形式总结以下文档的核心内容，每条要点清晰明确。'
        }

        prompt = type_prompts.get(summary_type, type_prompts['standard'])
        prompt += '\n\n文档内容如下：\n"""\n' + document_content[:15000] + '\n"""'

        messages = [
            {'role': 'system', 'content': '你是一个专业的文档分析助手，擅长总结文档内容和提取关键信息。'},
            {'role': 'user', 'content': prompt}
        ]

        return self._make_request(messages, max_tokens=3000, temperature=0.5)

    def chat_about_document(self, document_content, question, chat_history=None):
        if chat_history is None:
            chat_history = []

        system_prompt = f'''你是一个专业的文档问答助手。请基于以下文档内容回答用户的问题。
如果答案不在文档中，请明确告诉用户，并基于你的知识提供相关参考，但要说明这不是文档中的内容。

文档内容：
"""
{document_content[:15000]}
"""
'''

        messages = [{'role': 'system', 'content': system_prompt}]

        for msg in chat_history[-10:]:
            messages.append({'role': msg['role'], 'content': msg['content']})

        messages.append({'role': 'user', 'content': question})

        return self._make_request(messages, max_tokens=2000, temperature=0.7)


deepseek_service = DeepSeekService()
