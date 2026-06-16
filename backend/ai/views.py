import uuid
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
from django.db.models import Max, F
from documents.models import Document
from .models import Summary, ChatMessage
from .serializers import (
    SummarySerializer, SummaryRequestSerializer,
    ChatMessageSerializer, ChatRequestSerializer
)
from .services import deepseek_service
from accounts.models import UserProfile


class SummaryViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = SummarySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Summary.objects.filter(user=self.request.user).order_by('-created_at')


class SummarizeView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = SummaryRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        document_id = serializer.validated_data['document_id']
        summary_type = serializer.validated_data['summary_type']

        document = get_object_or_404(Document, id=document_id, user=request.user)

        if document.status != 'parsed':
            return Response(
                {'error': '文档尚未解析完成，请等待解析完成后再试'},
                status=status.HTTP_400_BAD_REQUEST
            )

        profile, created = UserProfile.objects.get_or_create(user=request.user)
        if not profile.can_use_ai():
            return Response(
                {'error': '今日使用次数已用完，请升级会员或明天再试'},
                status=status.HTTP_403_FORBIDDEN
            )

        existing = Summary.objects.filter(
            user=request.user,
            document=document,
            summary_type=summary_type
        ).first()
        if existing:
            return Response(SummarySerializer(existing).data)

        result = deepseek_service.summarize_document(document.content, summary_type)

        if not result['success']:
            return Response(
                {'error': result.get('error', 'AI总结失败')},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        summary = Summary.objects.create(
            user=request.user,
            document=document,
            summary_type=summary_type,
            content=result['content']
        )

        profile.increment_usage()

        return Response(
            SummarySerializer(summary).data,
            status=status.HTTP_201_CREATED
        )


class ChatView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = ChatRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        document_id = serializer.validated_data['document_id']
        session_id = serializer.validated_data.get('session_id') or str(uuid.uuid4())
        question = serializer.validated_data['question']

        document = get_object_or_404(Document, id=document_id, user=request.user)

        if document.status != 'parsed':
            return Response(
                {'error': '文档尚未解析完成，请等待解析完成后再试'},
                status=status.HTTP_400_BAD_REQUEST
            )

        profile, created = UserProfile.objects.get_or_create(user=request.user)
        if not profile.can_use_ai():
            return Response(
                {'error': '今日使用次数已用完，请升级会员或明天再试'},
                status=status.HTTP_403_FORBIDDEN
            )

        history_messages = ChatMessage.objects.filter(
            user=request.user,
            document=document,
            session_id=session_id
        ).order_by('created_at')

        chat_history = [
            {'role': msg.role, 'content': msg.content}
            for msg in history_messages
        ]

        user_msg = ChatMessage.objects.create(
            user=request.user,
            document=document,
            session_id=session_id,
            role='user',
            content=question
        )

        result = deepseek_service.chat_about_document(
            document.content,
            question,
            chat_history
        )

        if not result['success']:
            return Response(
                {'error': result.get('error', 'AI问答失败')},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        assistant_msg = ChatMessage.objects.create(
            user=request.user,
            document=document,
            session_id=session_id,
            role='assistant',
            content=result['content']
        )

        profile.increment_usage()

        return Response({
            'session_id': session_id,
            'message': ChatMessageSerializer(assistant_msg).data
        }, status=status.HTTP_200_OK)


class ChatHistoryView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, session_id):
        document_id = request.query_params.get('document_id')

        queryset = ChatMessage.objects.filter(
            user=request.user,
            session_id=session_id
        )

        if document_id:
            queryset = queryset.filter(document_id=document_id)

        messages = queryset.order_by('created_at')
        return Response(ChatMessageSerializer(messages, many=True).data)


class ChatSessionsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        document_id = request.query_params.get('document_id')

        queryset = ChatMessage.objects.filter(user=request.user)
        if document_id:
            queryset = queryset.filter(document_id=document_id)

        sessions = queryset.values('session_id', 'document_id').annotate(
            last_message_time=Max('created_at')
        ).order_by('-last_message_time')

        result = []
        for session in sessions:
            doc = Document.objects.filter(id=session['document_id']).first()
            last_msg = ChatMessage.objects.filter(
                session_id=session['session_id'],
                user=request.user
            ).order_by('-created_at').first()

            result.append({
                'session_id': session['session_id'],
                'document_id': session['document_id'],
                'document_title': doc.title if doc else '',
                'last_message': last_msg.content[:50] + '...' if last_msg and len(last_msg.content) > 50 else (last_msg.content if last_msg else ''),
                'updated_at': session['last_message_time']
            })

        return Response(result)
