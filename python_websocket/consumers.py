from channels.generic.websocket import AsyncWebsocketConsumer

# class ChatConsumer(AsyncWebsocketConsumer):

#     async def connect(self):
#         await self.accept()
        

#     async def receive(self, text_data):
#         print("Received message:", text_data)

#         await self.send(text_data=text_data)

#     async def disconnect(self, close_code):
#         print("User disconnected")

# class ChatConsumer(AsyncWebsocketConsumer):

#     async def connect(self):
#         await self.accept()

#         await self.channel_layer.group_add(
#         "chat_room",
#         self.channel_name
#     )

#     async def receive(self, text_data):
#       await self.channel_layer.group_send(
#         "chat_room",
#         {
#             "type": "chat.message",
#             "message": text_data,
            
#         }
#     )

#     async def chat_message(self, event):
#       await self.send(
#         text_data=event["message"]
#     )

#     async def disconnect(self, close_code):
#      await self.channel_layer.group_discard(
#         "chat_room",
#         self.channel_name
#     )

#     print("User disconnected")


class ChatConsumer(AsyncWebsocketConsumer):

    async def connect(self):
        await self.accept()

        await self.channel_layer.group_add(
        "chat_room",
        self.channel_name
    )

    async def receive(self, text_data):
     
     await self.channel_layer.group_send(
        "chat_room",
        {
            "type": "chat.message",
            "message": text_data,
            "sender": self.channel_name
        }
    )

    async def chat_message(self, event):

      if self.channel_name != event["sender"]:
        await self.send(
            text_data=event["message"]
        )

    async def disconnect(self, close_code):
     await self.channel_layer.group_discard(
        "chat_room",
        self.channel_name
    )

    print("User disconnected")