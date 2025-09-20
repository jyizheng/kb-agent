from django.urls import path
from .views import ChatAskView, TicketListView

urlpatterns = [
    path('chat/ask', ChatAskView.as_view()),
    path('tickets', TicketListView.as_view()),
]