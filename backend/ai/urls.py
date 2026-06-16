from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    SummaryViewSet, SummarizeView, ChatView,
    ChatHistoryView, ChatSessionsView
)

router = DefaultRouter()
router.register(r'summaries', SummaryViewSet, basename='summary')

urlpatterns = [
    path('', include(router.urls)),
    path('summarize/', SummarizeView.as_view(), name='summarize'),
    path('chat/', ChatView.as_view(), name='chat'),
    path('chat/sessions/', ChatSessionsView.as_view(), name='chat-sessions'),
    path('chat/<str:session_id>/', ChatHistoryView.as_view(), name='chat-history'),
]
