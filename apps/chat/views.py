from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from .models import ChatMessage
from apps.streams.models import Stream


@login_required
def chat_history(request, stream_id):
    stream = get_object_or_404(Stream, id=stream_id)
    msgs = stream.chat_messages.select_related('author').order_by('-created_at')[:100]
    return JsonResponse({'messages': [{
        'id': str(m.id), 'content': m.content,
        'author': m.author.get_display_name(),
        'author_color': m.author.avatar_color,
        'author_initials': m.author.get_initials(),
        'is_partner': m.author.is_partner,
        'timestamp': m.created_at.strftime('%H:%M'),
    } for m in reversed(list(msgs))]})
