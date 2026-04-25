from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import User
from apps.streams.models import Stream
from apps.support.models import Ticket
from apps.analytics.models import StreamMetric
import random


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        user = authenticate(request, username=request.POST.get('username'), password=request.POST.get('password'))
        if user:
            login(request, user)
            return redirect('dashboard')
        messages.error(request, 'Invalid credentials')
    return render(request, 'core/login.html')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        display_name = request.POST.get('display_name', username)
        COLORS = ['#9146ff','#00b5ad','#f97316','#3b82f6','#ec4899','#10b981','#f59e0b','#ef4444']
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already taken')
            return render(request, 'core/register.html')
        user = User.objects.create_user(
            username=username, password=password,
            display_name=display_name,
            avatar_color=random.choice(COLORS)
        )
        login(request, user)
        return redirect('dashboard')
    return render(request, 'core/register.html')


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def dashboard(request):
    my_streams = Stream.objects.filter(streamer=request.user).order_by('-started_at')[:5]
    live_streams = Stream.objects.filter(is_live=True).select_related('streamer')[:12]
    open_tickets = Ticket.objects.filter(assigned_to=request.user, status__in=['open','inprogress'])[:5]
    latest_metric = StreamMetric.objects.filter(stream__streamer=request.user).order_by('-recorded_at').first()

    # Aggregate stats
    total_views = sum(s.peak_viewers for s in my_streams)
    total_hours = sum((s.duration_seconds or 0) for s in my_streams) // 3600

    context = {
        'my_streams': my_streams,
        'live_streams': live_streams,
        'open_tickets': open_tickets,
        'latest_metric': latest_metric,
        'total_views': total_views,
        'total_hours': total_hours,
        'stream_count': my_streams.count(),
    }
    return render(request, 'core/dashboard.html', context)
