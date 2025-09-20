from django.db import models


class Ticket(models.Model):
    STATUS_CHOICES = [
        ("open", "Open"),
        ("pending", "Pending"),
        ("closed", "Closed"),
    ]
    question = models.TextField()
    user_contact = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=32, choices=STATUS_CHOICES, default="open")
    meta = models.JSONField(default=dict, blank=True)

    def __str__(self):
        return f"Ticket {self.id} - {self.status}"


class ChatMessage(models.Model):
    ROLE_CHOICES = [
        ("user", "User"),
        ("assistant", "Assistant"),
    ]
    session_id = models.CharField(max_length=128, db_index=True)
    role = models.CharField(max_length=32, choices=ROLE_CHOICES)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.session_id} {self.role}: {self.content[:30]}"