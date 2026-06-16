#!/usr/bin/env python3
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch

def create_test_pdf():
    c = canvas.Canvas('test_document.pdf', pagesize=letter)
    width, height = letter

    c.setFont('Helvetica-Bold', 20)
    c.drawString(1*inch, 10.5*inch, 'AI Document Summary Platform Test')

    c.setFont('Helvetica', 12)
    y = 10 * inch
    
    lines = [
        '',
        'This is a test document for PDF parsing functionality.',
        '',
        'This document contains the following sections:',
        '1. Project Overview',
        '2. Feature Introduction',
        '3. Technical Architecture',
        '4. Usage Instructions',
        '',
        '1. Project Overview',
        'The AI Document Summary Platform is an AI-powered document processing platform.',
        'It helps users quickly understand and master document content, improving work efficiency.',
        'The platform uses advanced natural language processing technology.',
        'It can automatically analyze document structure and extract key information.',
        '',
        '2. Feature Introduction',
        '- Document Upload: Supports PDF format uploads, up to 50MB.',
        '- AI Summary: Three summary modes - standard, detailed, and bullet points.',
        '- Document Q&A: Intelligent Q&A based on document content.',
        '- History: Save all summary and chat records.',
        '- Membership: VIP membership for unlimited AI usage.',
        '',
        '3. Technical Architecture',
        'Backend: Django framework with SQLite database.',
        'Frontend: Vue3 + Element Plus for modern UI.',
        'AI: DeepSeek LLM integration for powerful text understanding.',
        'Payment: Supports WeChat Pay and Alipay.',
        '',
        '4. Usage Instructions',
        '1. Register and login to your account.',
        '2. Upload PDF document and wait for parsing.',
        '3. Use AI summary to get document abstract.',
        '4. Use chat feature to ask questions about the document.',
        '5. Upgrade to VIP for unlimited usage.',
    ]

    for line in lines:
        c.drawString(1*inch, y, line)
        y -= 0.25 * inch
        if y < 1 * inch:
            c.showPage()
            c.setFont('Helvetica', 12)
            y = 10 * inch

    c.save()
    print('PDF created successfully')

if __name__ == '__main__':
    create_test_pdf()
