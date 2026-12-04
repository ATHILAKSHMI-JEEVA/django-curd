
from django.db import models
class ChatUser(models.Model):
    username = models.CharField(max_length=100, unique=True)
    password = models.CharField(max_length=250, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


class ChatConversation(models.Model):
    conversation_type = models.CharField(max_length=20)
    group_name = models.CharField(max_length=100, null=True, blank=True)
    created_by = models.ForeignKey(ChatUser,on_delete=models.CASCADE,null=True,blank=True,related_name="created_conversations")
    created_at = models.DateTimeField(auto_now_add=True)

class ChatMessage(models.Model):
    conversation = models.ForeignKey(ChatConversation, on_delete=models.CASCADE)
    sender = models.ForeignKey(ChatUser, on_delete=models.CASCADE)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)


class ChatParticipant(models.Model):
    conversation = models.ForeignKey(ChatConversation, on_delete=models.CASCADE)
    user = models.ForeignKey(ChatUser, on_delete=models.CASCADE)
    joined_at = models.DateTimeField(auto_now_add=True)


class ChatOnline(models.Model):
    conversation = models.ForeignKey(ChatConversation, on_delete=models.CASCADE)
    user = models.ForeignKey(ChatUser, on_delete=models.CASCADE)
    connected_at = models.DateTimeField(auto_now_add=True)
