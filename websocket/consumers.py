
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from urllib.parse import parse_qs
from .models import ChatUser, ChatParticipant, ChatOnline, ChatMessage
from .utils import verify_token


class ChatConsumer(AsyncWebsocketConsumer):

    # 1. CONNECT
    async def connect(self):

        self.conversation_id = self.scope["url_route"]["kwargs"]["conversation_id"]

        query_string = self.scope["query_string"].decode()
        token = parse_qs(query_string).get("token", [None])[0]

        if not token:
            await self.close()
            return

        payload = verify_token(token)

        if not payload:
            await self.close()
            return

        self.user_id = payload["user_id"]

        self.user = await self.get_participant()

        if self.user is None:
            await self.close()
            return

        self.room_group_name = f"conversation_{self.conversation_id}"

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()

        await self.set_online()

        await self.broadcast_online_users()


    # 2. CHECK USER AND PARTICIPANT
    @database_sync_to_async
    def get_participant(self):

        try:
            user = ChatUser.objects.get(id=self.user_id)

            participant = ChatParticipant.objects.filter(
                conversation_id=self.conversation_id,
                user=user
            ).exists()

            if participant:
                return user

            return None

        except ChatUser.DoesNotExist:
            return None


    # 3. CHECK PARTICIPANT AGAIN
    @database_sync_to_async
    def check_participant(self):

        return ChatParticipant.objects.filter(
            conversation_id=self.conversation_id,
            user_id=self.user_id
        ).exists()


    # 4. SAVE ONLINE USER
    @database_sync_to_async
    def set_online(self):

        ChatOnline.objects.get_or_create(
            conversation_id=self.conversation_id,
            user_id=self.user_id
        )


    # 5. GET ONLINE USERS
    @database_sync_to_async
    def get_online_users(self):

        online_users = ChatOnline.objects.filter(
            conversation_id=self.conversation_id
        ).select_related("user")

        return [
            {
                "user_id": online.user.id,
                "username": online.user.username
            }
            for online in online_users
        ]


    # 6. BROADCAST ONLINE USERS
    async def broadcast_online_users(self):

        users = await self.get_online_users()

        await self.channel_layer.group_send(
            self.room_group_name,
            {
                "type": "online.users",
                "users": users
            }
        )


    # 7. RECEIVE ONLINE USERS EVENT
    async def online_users(self, event):

        users = event["users"]

        usernames = []

        for user in users:
            usernames.append(user["username"])

        message = "Online users: " + ", ".join(usernames)

        await self.send(text_data=message)


    # 8. SAVE MESSAGE
    @database_sync_to_async
    def save_message(self, message):

        ChatMessage.objects.create(
            conversation_id=self.conversation_id,
            sender_id=self.user_id,
            message=message
        )


    # 9. RECEIVE MESSAGE
    async def receive(self, text_data):

        participant = await self.check_participant()

        if not participant:
            await self.close()
            return

        message = text_data

        if not message or not message.strip():
            return

        await self.save_message(message)

        await self.channel_layer.group_send(
            self.room_group_name,
            {
                "type": "chat.message",
                "message": message,
                "sender": self.user.username,
                "sender_id": self.user.id,
                "sender_channel": self.channel_name
            }
        )


    # 10. BROADCAST MESSAGE
    async def chat_message(self, event):

        participant = await self.check_participant()

        if not participant:
            await self.close()
            return

        if event["sender_channel"] == self.channel_name:
            return

        await self.send(text_data=event["message"])


    # 11. DELETE OFFLINE USER
    @database_sync_to_async
    def set_offline(self):

        ChatOnline.objects.filter(
            conversation_id=self.conversation_id,
            user_id=self.user_id
        ).delete()


    # 12. HANDLE REMOVED MEMBER
    async def member_removed(self, event):

        removed_user_id = event["user_id"]

        if str(self.user_id) == str(removed_user_id):

            await self.set_offline()

            await self.channel_layer.group_discard(
                self.room_group_name,
                self.channel_name
            )

            await self.close()

            await self.broadcast_online_users()


    # 13. DISCONNECT
    async def disconnect(self, close_code):

        if hasattr(self, "room_group_name"):

            await self.set_offline()

            await self.channel_layer.group_discard(
                self.room_group_name,
                self.channel_name
            )

            await self.broadcast_online_users()
