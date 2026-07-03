import json

from channels.generic.websocket import AsyncJsonWebsocketConsumer


class DashboardConsumer(AsyncJsonWebsocketConsumer):
    """Diffuse en temps réel les alertes, interventions et positions des camions."""

    GROUP_NAME = 'dashboard_supervision'

    async def connect(self):
        await self.channel_layer.group_add(self.GROUP_NAME, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.GROUP_NAME, self.channel_name)

    async def dashboard_event(self, event):
        await self.send_json(event['data'])
