import os
import abc


class BasePDFParser(abc.ABC):
    name = 'base'

    @abc.abstractmethod
    def open_pdf(self, file_path):
        pass

    @abc.abstractmethod
    def get_page_count(self, pdf_obj):
        pass

    @abc.abstractmethod
    def get_pages(self, pdf_obj):
        pass

    @abc.abstractmethod
    def extract_page_text(self, page_obj):
        pass

    @abc.abstractmethod
    def close_pdf(self, pdf_obj):
        pass

    def parse(self, file_path):
        result = {
            'success': False,
            'content': '',
            'page_count': 0,
            'error': None,
            'parser': self.name
        }

        try:
            pdf_obj = self.open_pdf(file_path)
            try:
                result['page_count'] = self.get_page_count(pdf_obj)
                result['content'] = self._extract_pages_text(pdf_obj)
                result['success'] = True
            finally:
                self.close_pdf(pdf_obj)
        except Exception as e:
            result['error'] = f'{self.name}解析失败: {str(e)}'

        return result

    def _extract_pages_text(self, pdf_obj):
        content_list = []
        for page in self.get_pages(pdf_obj):
            text = self.extract_page_text(page)
            if text:
                content_list.append(text)
        return '\n\n'.join(content_list)


class PDFPlumberParser(BasePDFParser):
    name = 'pdfplumber'

    def open_pdf(self, file_path):
        import pdfplumber
        return pdfplumber.open(file_path)

    def get_page_count(self, pdf_obj):
        return len(pdf_obj.pages)

    def get_pages(self, pdf_obj):
        return pdf_obj.pages

    def extract_page_text(self, page_obj):
        return page_obj.extract_text()

    def close_pdf(self, pdf_obj):
        pdf_obj.close()


class PyPDF2Parser(BasePDFParser):
    name = 'pypdf2'

    def open_pdf(self, file_path):
        from PyPDF2 import PdfReader
        return PdfReader(file_path)

    def get_page_count(self, pdf_obj):
        return len(pdf_obj.pages)

    def get_pages(self, pdf_obj):
        return pdf_obj.pages

    def extract_page_text(self, page_obj):
        return page_obj.extract_text()

    def close_pdf(self, pdf_obj):
        pass


class PDFParserChain:
    def __init__(self, parsers=None):
        self.parsers = parsers or [
            PDFPlumberParser(),
            PyPDF2Parser(),
        ]
        self.last_error = None

    def parse(self, file_path):
        result = {
            'success': False,
            'content': '',
            'page_count': 0,
            'error': None,
            'parser': None
        }

        if not os.path.exists(file_path):
            result['error'] = '文件不存在'
            return result

        for parser in self.parsers:
            parse_result = parser.parse(file_path)
            if parse_result['success']:
                return parse_result
            self.last_error = parse_result['error']

        result['error'] = self.last_error or '所有解析器均失败'
        return result


_pdf_parser_chain = PDFParserChain()


def parse_pdf(file_path):
    return _pdf_parser_chain.parse(file_path)


def get_file_size(file_path):
    try:
        return os.path.getsize(file_path)
    except Exception:
        return 0


def process_document_parsing(document, file_path):
    document.status = 'parsing'
    document.save()

    parse_result = parse_pdf(file_path)

    if parse_result['success']:
        document.content = parse_result['content']
        document.page_count = parse_result['page_count']
        document.status = 'parsed'
    else:
        document.status = 'failed'

    if not document.title or document.title == '':
        document.title = os.path.basename(document.file.name)

    document.save()

    return document, parse_result
