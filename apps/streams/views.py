from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.utils import timezone
from .models import Stream
import json


@login_required
def stream_studio(request, stream_id=None):
    """The main OBS-like streaming studio page."""
    if stream_id:
        stream = get_object_or_404(Stream, id=stream_id, streamer=request.user)
    else:
        # Get or create current stream
        stream = Stream.objects.filter(streamer=request.user, is_live=True).first()
        if not stream:
            stream = Stream.objects.filter(streamer=request.user).first()

    all_streams = Stream.objects.filter(streamer=request.user).order_by('-started_at')[:10]
    return render(request, 'streams/studio.html', {
        'stream': stream,
        'all_streams': all_streams,
        'stream_key': request.user.stream_key,
    })


@login_required
@require_POST
def go_live(request):
    data = json.loads(request.body)
    stream = Stream.objects.create(
        streamer=request.user,
        title=data.get('title', 'My Stream'),
        category=data.get('category', 'gaming'),
        tags=data.get('tags', ''),
        is_live=True,
        started_at=timezone.now(),
    )
    return JsonResponse({'id': str(stream.id), 'success': True})


@login_required
@require_POST
def end_stream(request, stream_id):
    stream = get_object_or_404(Stream, id=stream_id, streamer=request.user)
    stream.is_live = False
    stream.ended_at = timezone.now()
    duration = (stream.ended_at - stream.started_at).seconds
    stream.duration_seconds = duration
    stream.save()
    return JsonResponse({'success': True, 'duration': stream.duration_fmt()})


@login_required
def browse(request):
    category = request.GET.get('category', '')
    streams = Stream.objects.filter(is_live=True).select_related('streamer')
    if category:
        streams = streams.filter(category=category)
    return render(request, 'streams/browse.html', {
        'streams': streams,
        'category': category,
        'categories': Stream._meta.get_field('category').choices,
    })


def stream_detail(request, stream_id):
    stream = get_object_or_404(Stream, id=stream_id)
    return render(request, 'streams/detail.html', {'stream': stream})
