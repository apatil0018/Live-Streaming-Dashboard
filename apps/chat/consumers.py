import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.utils import timezone


class StreamChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.stream_id = self.scope['url_route']['kwargs']['stream_id']
        self.room = f'chat_{self.stream_id}'
        self.user = self.scope['user']

        await self.channel_layer.group_add(self.room, self.channel_name)
        await self.accept()

        # send viewer join event
        await self.channel_layer.group_send(self.room, {
            'type': 'viewer_event',
            'event': 'join',
            'user': self.user.get_display_name() if self.user.is_authenticated else 'Anonymous',
        })

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.room, self.channel_name)

    async def receive(self, text_data):
        data = json.loads(text_data)
        msg_type = data.get('type', 'chat')

        if msg_type == 'chat' and self.user.is_authenticated:
            content = data.get('content', '').strip()[:500]
            if not content:
                return
            msg = await self.save_message(content)
            await self.channel_layer.group_send(self.room, {
                'type': 'chat_message',
                'id': str(msg.id),
                'content': content,
                'author': self.user.get_display_name(),
                'author_initials': self.user.get_initials(),
                'author_color': self.user.avatar_color,
                'is_partner': self.user.is_partner,
                'timestamp': msg.created_at.strftime('%H:%M'),
            })

    async def chat_message(self, event):
        await self.send(text_data=json.dumps({**event}))

    async def viewer_event(self, event):
        await self.send(text_data=json.dumps({**event}))

    @database_sync_to_async
    def save_message(self, content):
        from apps.chat.models import ChatMessage
        from apps.streams.models import Stream
        stream = Stream.objects.get(id=self.stream_id)
        return ChatMessage.objects.create(stream=stream, author=self.user, content=content)
