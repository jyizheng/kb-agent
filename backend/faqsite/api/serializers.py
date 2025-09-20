from rest_framework import serializers
from .models import Ticket


class ChatAskSerializer(serializers.Serializer):
    sessionId = serializers.CharField(max_length=128)
    message = serializers.CharField()
    userContact = serializers.CharField(max_length=255, required=False, allow_blank=True)


class TicketSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ticket
        fields = ["id", "question", "status", "created_at", "user_contact"]
        read_only_fields = fields