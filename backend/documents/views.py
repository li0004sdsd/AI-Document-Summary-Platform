from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from django.db.models import Q
from .models import Document
from .serializers import (
    DocumentSerializer, DocumentDetailSerializer, DocumentUploadSerializer
)
from .utils import parse_pdf, get_file_size
import os


class DocumentViewSet(viewsets.ModelViewSet):
    serializer_class = DocumentSerializer
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def get_queryset(self):
        return Document.objects.filter(user=self.request.user).order_by('-created_at')

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return DocumentDetailSerializer
        elif self.action == 'create':
            return DocumentUploadSerializer
        return DocumentSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        document = serializer.save(user=request.user)
        document.file_type = 'pdf'
        document.file_size = document.file.size
        document.status = 'parsing'
        document.save()

        file_path = document.file.path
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

        return Response(
            DocumentDetailSerializer(document, context={'request': request}).data,
            status=status.HTTP_201_CREATED
        )

    @action(detail=False, methods=['get'])
    def search(self, request):
        keyword = request.query_params.get('keyword', '')
        if keyword:
            queryset = self.get_queryset().filter(
                Q(title__icontains=keyword) | Q(content__icontains=keyword)
            )
        else:
            queryset = self.get_queryset()
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def reparse(self, request, pk=None):
        document = self.get_object()
        document.status = 'parsing'
        document.save()

        file_path = document.file.path
        parse_result = parse_pdf(file_path)

        if parse_result['success']:
            document.content = parse_result['content']
            document.page_count = parse_result['page_count']
            document.status = 'parsed'
        else:
            document.status = 'failed'

        document.save()

        return Response(
            DocumentDetailSerializer(document, context={'request': request}).data
        )
