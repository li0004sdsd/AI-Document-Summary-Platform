import pdfplumber
from PyPDF2 import PdfReader
import os


def parse_pdf(file_path):
    result = {
        'success': False,
        'content': '',
        'page_count': 0,
        'error': None
    }

    try:
        if not os.path.exists(file_path):
            result['error'] = '文件不存在'
            return result

        with pdfplumber.open(file_path) as pdf:
            result['page_count'] = len(pdf.pages)
            content_list = []
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    content_list.append(text)
            result['content'] = '\n\n'.join(content_list)
            result['success'] = True

    except Exception as e:
        try:
            reader = PdfReader(file_path)
            result['page_count'] = len(reader.pages)
            content_list = []
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    content_list.append(text)
            result['content'] = '\n\n'.join(content_list)
            result['success'] = True
        except Exception as e2:
            result['error'] = f'PDF解析失败: {str(e)}'
            result['success'] = False

    return result


def get_file_size(file_path):
    try:
        return os.path.getsize(file_path)
    except Exception:
        return 0
