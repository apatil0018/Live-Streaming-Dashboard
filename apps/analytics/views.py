from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from apps.streams.models import Stream
from .models import StreamMetric, Alert


@login_required
def analytics_dashboard(request):
    streams = Stream.objects.filter(streamer=request.user).order_by('-started_at')[:20]
    alerts = Alert.objects.filter(user=request.user, acknowledged=False)[:10]

    # Build chart data (last 20 metrics for each stream)
    chart_data = []
    for s in streams[:5]:
        metrics = s.metrics.order_by('recorded_at')[:30]
        chart_data.append({
            'stream_id': str(s.id),
            'title': s.title,
            'viewers': [m.viewer_count for m in metrics],
            'timestamps': [m.recorded_at.strftime('%H:%M') for m in metrics],
        })

    return render(request, 'analytics/dashboard.html', {
        'streams': streams,
        'alerts': alerts,
        'chart_data': chart_data,
    })


@login_required
def stream_analytics(request, stream_id):
    stream = get_object_or_404(Stream, id=stream_id, streamer=request.user)
    metrics = stream.metrics.order_by('recorded_at')
    return JsonResponse({
        'viewers': [m.viewer_count for m in metrics],
        'chat_rpm': [m.chat_messages_per_min for m in metrics],
        'bitrate': [m.bitrate_kbps for m in metrics],
        'timestamps': [m.recorded_at.strftime('%H:%M:%S') for m in metrics],
    })
