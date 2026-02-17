import json
from channels.generic.websocket import AsyncWebsocketConsumer

class ExamConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.submission_id = self.scope['url_route']['kwargs']['submission_id']
        self.room_group_name = f'exam_{self.submission_id}'

        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()

    async def disconnect(self, close_code):
        # Leave room group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    # Receive message from WebSocket
    async def receive(self, text_data):
        text_data_json = json.loads(text_data)
        message = text_data_json.get('message')
        event_type = text_data_json.get('event_type')

        # Send message to room group
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'exam_message',
                'message': message,
                'event_type': event_type
            }
        )

    # Receive message from room group
    async def exam_message(self, event):
        message = event['message']
        event_type = event.get('event_type', 'info')

        # Send message to WebSocket
        await self.send(text_data=json.dumps({
            'message': message,
            'event_type': event_type
        }))
