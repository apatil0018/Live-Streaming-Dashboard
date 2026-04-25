# 📡 StreamDesk — Live Streaming Dashboard

A Twitch-inspired real-time streaming platform built with Django + Channels (WebSockets).

---

## 🚀 Features

| Module | Features |
|--------|----------|
| **Studio** | OBS-style studio UI, animated preview canvas, Go Live / End Stream, stream key display |
| **Live Chat** | WebSocket-powered chat per stream, partner badges, viewer join events |
| **Analytics** | Real-time metrics via WebSocket (viewers, bitrate, FPS, CPU), Chart.js viewer graph, alerts system |
| **Browse** | Live stream directory with category filters, viewer counts |
| **Support** | Ticket system with priorities, categories, threaded replies, status tabs |
| **Auth** | Register/login with randomised avatar colours, stream key auto-generated |

---

## 🛠 Quick Start

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

python manage.py migrate
python manage.py createsuperuser

# Run with WebSocket support (required for real-time features)
daphne -p 8000 config.asgi:application
```
daphne -b 127.0.0.1 -p 8000 config.asgi:application

> ⚠️ Use **daphne**, not `runserver`, for WebSocket support.

Visit → **http://localhost:8000**  
Admin → **http://localhost:8000/admin**

---

## 📁 Project Structure

```
streamdesk/
├── config/
│   ├── settings.py        # Django + Channels config
│   ├── urls.py
│   └── asgi.py            # WebSocket routing
├── apps/
│   ├── core/              # User model, auth, dashboard
│   ├── streams/           # Stream model, studio, browse, RTMP
│   ├── chat/              # ChatMessage model, WS consumer
│   ├── analytics/         # Metrics, alerts, live WS push
│   └── support/           # Tickets + threaded replies
├── static/
│   ├── css/streamdesk.css  # Full dark-pro design system
│   └── js/studio.js        # Studio WebSocket + canvas
└── templates/
    ├── core/              # base.html, dashboard, login, register
    ├── streams/           # studio.html, browse.html, detail.html
    ├── analytics/         # dashboard.html (Chart.js + WS)
    └── support/           # tickets.html, ticket_detail.html
```

---

## 🎨 Design System

- **Font**: Barlow (UI) + Share Tech Mono (data/code)
- **Palette**: `#0e0e10` dark base, `#9146ff` Twitch-purple accent, `#eb0400` live red
- **Components**: stat tiles, live badges, metric cells, sparklines, stream cards, kanban-style ticket tabs

---

## ⚡ Real-Time Architecture

```
Browser ←── WebSocket ──→ Django Channels (ASGI)
                               │
                    ┌──────────┴──────────┐
              ChatConsumer        AnalyticsConsumer
              (per stream)        (pushes metrics every 3s)
```

The `InMemoryChannelLayer` is used by default (no Redis needed for dev).  
For production, add `channels-redis` and update `CHANNEL_LAYERS` in settings.

---

## 🚢 Production Deployment

```bash
pip install channels-redis gunicorn

# settings.py
CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels_redis.core.RedisChannelLayer',
        'CONFIG': {'hosts': [('127.0.0.1', 6379)]},
    }
}

python manage.py collectstatic
daphne -b 0.0.0.0 -p 8000 config.asgi:application
```
