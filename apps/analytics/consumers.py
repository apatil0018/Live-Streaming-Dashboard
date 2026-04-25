import json, random, asyncio
from channels.generic.websocket import AsyncWebsocketConsumer


class AnalyticsConsumer(AsyncWebsocketConsumer):
    """Pushes simulated live metrics every 3s for the studio dashboard."""

    async def connect(self):
        self.stream_id = self.scope['url_route']['kwargs']['stream_id']
        self.room = f'analytics_{self.stream_id}'
        self.user = self.scope['user']
        if not self.user.is_authenticated:
            await self.close()
            return
        await self.channel_layer.group_add(self.room, self.channel_name)
        await self.accept()
        self.running = True
        asyncio.ensure_future(self.push_metrics())

    async def disconnect(self, close_code):
        self.running = False
        await self.channel_layer.group_discard(self.room, self.channel_name)

    async def receive(self, text_data):
        pass

    async def push_metrics(self):
        base_viewers = random.randint(80, 500)
        while self.running:
            jitter = random.randint(-15, 25)
            viewers = max(0, base_viewers + jitter)
            base_viewers = viewers
            metric = {
                'type': 'metric',
                'viewers': viewers,
                'chat_rpm': round(random.uniform(10, 120), 1),
                'bitrate': random.randint(3500, 6000),
                'fps': round(random.uniform(58.5, 60.2), 1),
                'cpu': round(random.uniform(18, 55), 1),
                'new_followers': random.randint(0, 3),
                'ts': asyncio.get_event_loop().time(),
            }
            try:
                await self.send(text_data=json.dumps(metric))
            except Exception:
                break
            await asyncio.sleep(3)

    async def analytics_update(self, event):
        await self.send(text_data=json.dumps(event))
