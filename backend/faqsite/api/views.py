from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
from .serializers import ChatAskSerializer, TicketSerializer
from .models import ChatMessage, Ticket
from . import llm


class ChatAskView(APIView):
    def post(self, request):
        serializer = ChatAskSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        session_id = data["sessionId"]
        message = data["message"].strip()
        user_contact = data.get("userContact", "")

        ChatMessage.objects.create(session_id=session_id, role="user", content=message)

        result = llm.answer_question(message)
        confidence = result["confidence"]
        ticket_id = None

        if confidence < settings.ANSWER_CONFIDENCE_THRESHOLD:
            ticket = Ticket.objects.create(
                question=message,
                user_contact=user_contact,
                meta={
                    "confidence": confidence,
                    "usedKbSnippets": result["usedKbSnippets"],
                },
            )
            ticket_id = ticket.id
            result["answer"] = f"已为您创建工单 #{ticket_id}，我们的客服会尽快跟进。"

        ChatMessage.objects.create(session_id=session_id, role="assistant", content=result["answer"])

        payload = {
            "answer": result["answer"],
            "usedKbSnippets": result["usedKbSnippets"],
            "confidence": confidence,
        }
        if ticket_id is not None:
            payload["ticketId"] = ticket_id
        return Response(payload, status=status.HTTP_200_OK)


class TicketListView(APIView):
    def get(self, request):
        qs = Ticket.objects.order_by('-created_at')
        return Response(TicketSerializer(qs, many=True).data)