from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import Ticket, TicketReply
import json


@login_required
def ticket_list(request):
    tickets = Ticket.objects.filter(submitter=request.user).order_by('-created_at')
    return render(request, 'support/tickets.html', {'tickets': tickets})


@login_required
@require_POST
def create_ticket(request):
    data = json.loads(request.body)
    ticket = Ticket.objects.create(
        submitter=request.user,
        subject=data.get('subject', '').strip(),
        description=data.get('description', '').strip(),
        category=data.get('category', 'other'),
        priority=data.get('priority', 'normal'),
    )
    return JsonResponse({'id': str(ticket.id), 'success': True})


@login_required
def ticket_detail(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id)
    if ticket.submitter != request.user and not request.user.is_staff:
        return redirect('ticket_list')
    replies = ticket.replies.select_related('author').all()
    return render(request, 'support/ticket_detail.html', {'ticket': ticket, 'replies': replies})


@login_required
@require_POST
def add_reply(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id)
    data = json.loads(request.body)
    reply = TicketReply.objects.create(
        ticket=ticket, author=request.user,
        content=data.get('content', '').strip(),
        is_staff_reply=request.user.is_staff,
    )
    if ticket.status == 'open':
        ticket.status = 'inprogress'
        ticket.save()
    return JsonResponse({
        'id': str(reply.id), 'content': reply.content,
        'author': reply.author.get_display_name(),
        'author_color': reply.author.avatar_color,
        'is_staff': reply.is_staff_reply,
        'timestamp': reply.created_at.strftime('%b %d, %H:%M'),
    })
