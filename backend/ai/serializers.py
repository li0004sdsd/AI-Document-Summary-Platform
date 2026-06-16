from rest_framework import serializers
from .models import Summary, ChatMessage


class SummarySerializer(serializers.ModelSerializer):
    document_title = serializers.CharField(source='document.title', read_only=True)

    class Meta:
        model = Summary
        fields = ['id', 'document', 'document_title', 'summary_type', 'content', 'created_at']
        read_only_fields = ['content', 'created_at']


class SummaryRequestSerializer(serializers.Serializer):
    document_id = serializers.IntegerField()
    summary_type = serializers.ChoiceField(
        choices=['standard', 'detailed', 'bullet'],
        default='standard'
    )


class ChatMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatMessage
        fields = ['id', 'role', 'content', 'created_at']


class ChatRequestSerializer(serializers.Serializer):
    document_id = serializers.IntegerField()
    session_id = serializers.CharField(max_length=100, required=False)
    question = serializers.CharField()


class ChatSessionSerializer(serializers.Serializer):
    session_id = serializers.CharField()
    document_id = serializers.IntegerField()
    document_title = serializers.CharField()
    last_message = serializers.CharField()
    updated_at = serializers.DateTimeField()
