from django.test import TestCase
from rest_framework.test import APIClient
from django.conf import settings
from api.models import Ticket


class ChatAskTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_answer_from_kb_no_ticket(self):
        resp = self.client.post('/api/chat/ask', {
            'sessionId': 's1',
            'message': '请问退款流程是什么',
        }, format='json')
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        # When knowledge base matches, answer should contain snippet not create ticket
        self.assertIn('退款流程', data['answer'])
        self.assertNotIn('ticketId', data)

    def test_low_confidence_creates_ticket(self):
        resp = self.client.post('/api/chat/ask', {
            'sessionId': 's2',
            'message': '火星移民政策是什么',
            'userContact': 'user@example.com'
        }, format='json')
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertIn('ticketId', data)
        self.assertTrue(Ticket.objects.filter(id=data['ticketId']).exists())
        self.assertLess(data['confidence'], settings.ANSWER_CONFIDENCE_THRESHOLD)


class TicketListTests(TestCase):
    def test_ticket_list(self):
        t = Ticket.objects.create(question='Q1', user_contact='u')
        resp = self.client.get('/api/tickets')
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertGreaterEqual(len(data), 1)
        self.assertTrue(any(item['id'] == t.id for item in data))