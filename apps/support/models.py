from django.db import models
from django.conf import settings
import uuid


class Ticket(models.Model):
    STATUS = [('open','Open'),('inprogress','In Progress'),('resolved','Resolved'),('closed','Closed')]
    PRIORITY = [('low','Low'),('normal','Normal'),('high','High'),('urgent','Urgent')]
    CATEGORY = [('stream','Streaming Issue'),('account','Account'),('billing','Billing'),('abuse','Abuse Report'),('other','Other')]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    submitter = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='submitted_tickets')
    assigned_to = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_tickets')
    subject = models.CharField(max_length=300)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS, default='open')
    priority = models.CharField(max_length=10, choices=PRIORITY, default='normal')
    category = models.CharField(max_length=20, choices=CATEGORY, default='other')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"#{str(self.id)[:8]} — {self.subject}"

    def priority_color(self):
        return {'low':'#10b981','normal':'#6366f1','high':'#f59e0b','urgent':'#ef4444'}[self.priority]

    def status_color(self):
        return {'open':'#9146ff','inprogress':'#3b82f6','resolved':'#10b981','closed':'#6b7280'}[self.status]


class TicketReply(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name='replies')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    content = models.TextField()
    is_staff_reply = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']
