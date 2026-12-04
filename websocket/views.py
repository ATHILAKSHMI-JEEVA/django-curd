
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import (
    ChatUser,
    ChatConversation,
    ChatParticipant,
    ChatMessage,
    ChatOnline
)
from django.contrib.auth.hashers import check_password, make_password
from .utils import generate_token, verify_token


# 1. USER REGISTRATION
@api_view(["POST"])
def create_user(request):

    username = request.data.get("username")
    password = request.data.get("password")

    if not username or not password:
        return Response({
            "message": "Username and password required"
        }, status=400)

    if ChatUser.objects.filter(username=username).exists():
        return Response({
            "message": "Username already exists"
        }, status=400)

    user = ChatUser.objects.create(
        username=username,
        password=make_password(password)
    )

    return Response({
        "message": "User created successfully",
        "user_id": user.id,
        "username": user.username
    }, status=201)


# 2. USER LOGIN
@api_view(["POST"])
def login_user(request):

    username = request.data.get("username")
    password = request.data.get("password")

    if not username or not password:
        return Response({
            "message": "Username and password required"
        }, status=400)

    try:
        user = ChatUser.objects.get(username=username)

    except ChatUser.DoesNotExist:
        return Response({
            "message": "Invalid username or password"
        }, status=401)

    if not check_password(password, user.password):
        return Response({
            "message": "Invalid username or password"
        }, status=401)

    token = generate_token(user)

    return Response({
        "message": "Login successful",
        "user_id": user.id,
        "username": user.username,
        "access_token": token
    })


# 3. CREATE PRIVATE CHAT
@api_view(["POST"])
def create_private_chat(request):

    token = request.headers.get("Authorization")

    if not token:
        return Response({
            "message": "Token required"
        }, status=401)

    token = token.replace("Bearer ", "")
    payload = verify_token(token)

    if payload is None:
        return Response({
            "message": "Invalid token"
        }, status=401)

    logged_user_id = payload["user_id"]
    other_user_id = request.data.get("user_id")

    if not other_user_id:
        return Response({
            "message": "user_id required"
        }, status=400)

    try:
        logged_user = ChatUser.objects.get(id=logged_user_id)
        other_user = ChatUser.objects.get(id=other_user_id)

    except ChatUser.DoesNotExist:
        return Response({
            "message": "User not found"
        }, status=404)

    if logged_user.id == other_user.id:
        return Response({
            "message": "Cannot chat with yourself"
        }, status=400)

    participants = ChatParticipant.objects.filter(
        user=logged_user,
        conversation__conversation_type="private"
    )

    for participant in participants:

        exists = ChatParticipant.objects.filter(
            conversation=participant.conversation,
            user=other_user
        ).exists()

        if exists:
            return Response({
                "message": "Chat already exists",
                "conversation_id": participant.conversation.id
            })

    
    conversation = ChatConversation.objects.create(
        conversation_type="private"
    )

    ChatParticipant.objects.create(
        conversation=conversation,
        user=logged_user
    )

    ChatParticipant.objects.create(
        conversation=conversation,
        user=other_user
    )

    return Response({
        "message": "Private chat created",
        "conversation_id": conversation.id
    }, status=201)



@api_view(["POST"])
def create_group_chat(request):

    token = request.headers.get("Authorization")

    if not token:
        return Response({
            "message": "Token required"
        }, status=401)

    token = token.replace("Bearer ", "")
    payload = verify_token(token)

    if payload is None:
        return Response({
            "message": "Invalid token"
        }, status=401)

    logged_user_id = payload["user_id"]

    group_name = request.data.get("group_name")
    user_ids = request.data.get("user_ids")

    if not group_name or not user_ids:
        return Response({
            "message": "group name and user ids required"
        }, status=400)

    if not isinstance(user_ids, list):
        return Response({
            "message": "user ids must be a list"
        }, status=400)

    try:
        logged_user = ChatUser.objects.get(id=logged_user_id)
        other_users = []

        for user_id in user_ids:
            user = ChatUser.objects.get(id=user_id)
            if user.id != logged_user.id:
                other_users.append(user)

        
        conversation = ChatConversation.objects.create(
            conversation_type="group",
            group_name=group_name,
            created_by=logged_user
        )

        
        ChatParticipant.objects.create(
            conversation=conversation,
            user=logged_user
        )

        
        for user in other_users:
            ChatParticipant.objects.create(
                conversation=conversation,
                user=user
            )

    except ChatUser.DoesNotExist:
        return Response({
            "message": "User not found"
        }, status=404)

    return Response({
        "message": "Group created successfully",
        "conversation_id": conversation.id,
        "group_name": conversation.group_name
    }, status=201)



@api_view(["GET"])
def get_conversation(request, conversation_id):

    token = request.headers.get("Authorization")

    if not token:
        return Response({
            "message": "Token required"
        }, status=401)

    token = token.replace("Bearer ", "")
    payload = verify_token(token)

    if payload is None:
        return Response({
            "message": "Invalid token"
        }, status=401)

    logged_user_id = payload["user_id"]

    try:
        conversation = ChatConversation.objects.get(
            id=conversation_id
        )

    except ChatConversation.DoesNotExist:
        return Response({
            "message": "Conversation not found"
        }, status=404)

   
    participant_exists = ChatParticipant.objects.filter(
        conversation=conversation,
        user_id=logged_user_id
    ).exists()

    if not participant_exists:
        return Response({
            "message": "You are not a participant in this conversation"
        }, status=403)

    participants = ChatParticipant.objects.filter(
        conversation=conversation
    )

    users = []

    for participant in participants:
        users.append({
            "user_id": participant.user.id,
            "username": participant.user.username
        })

    return Response({
        "conversation_id": conversation.id,
        "conversation_type": conversation.conversation_type,
        "group_name": conversation.group_name,
        "participants": users
    })



@api_view(["GET"])
def get_messages(request, conversation_id):

    token = request.headers.get("Authorization")

    if not token:
        return Response({
            "message": "Token required"
        }, status=401)

    token = token.replace("Bearer ", "")
    payload = verify_token(token)

    if payload is None:
        return Response({
            "message": "Invalid token"
        }, status=401)

    logged_user_id = payload["user_id"]

    try:
        conversation = ChatConversation.objects.get(
            id=conversation_id
        )

    except ChatConversation.DoesNotExist:
        return Response({
            "message": "Conversation not found"
        }, status=404)

    
    participant_exists = ChatParticipant.objects.filter(
        conversation=conversation,
        user_id=logged_user_id
    ).exists()

    if not participant_exists:
        return Response({
            "message": "You are not a participant"
        }, status=403)

    messages = ChatMessage.objects.filter(
        conversation=conversation
    ).order_by("created_at")

    data = []

    for message in messages:
        data.append({
            "message_id": message.id,
            "sender_id": message.sender.id,
            "sender_name": message.sender.username,
            "message": message.message,
            "created_at": message.created_at
        })

    return Response(data)



@api_view(["PUT"])
def update_group_name(request, conversation_id):

    token = request.headers.get("Authorization")

    if not token:
        return Response({
            "message": "Token required"
        }, status=401)

    token = token.replace("Bearer ", "")
    payload = verify_token(token)

    if payload is None:
        return Response({
            "message": "Invalid token"
        }, status=401)

    logged_user_id = payload["user_id"]

    try:
        conversation = ChatConversation.objects.get(
            id=conversation_id
        )

    except ChatConversation.DoesNotExist:
        return Response({
            "message": "Conversation not found"
        }, status=404)

    if conversation.conversation_type != "group":
        return Response({
            "message": "This is not a group"
        }, status=400)

    if conversation.created_by_id != logged_user_id:
        return Response({
            "message": "Only group admin can update group name"
        }, status=403)

    group_name = request.data.get("group_name")

    if not group_name:
        return Response({
            "message": "Group name required"
        }, status=400)

    conversation.group_name = group_name
    conversation.save()

    return Response({
        "message": "Group name updated successfully",
        "conversation_id": conversation.id,
        "group_name": conversation.group_name
    })



@api_view(["DELETE"])
def remove_group_member(request, conversation_id):

    token = request.headers.get("Authorization")

    if not token:
        return Response({
            "message": "Token required"
        }, status=401)

    token = token.replace("Bearer ", "")
    payload = verify_token(token)

    if payload is None:
        return Response({
            "message": "Invalid token"
        }, status=401)

    logged_user_id = payload["user_id"]

    try:
        conversation = ChatConversation.objects.get(
            id=conversation_id
        )

    except ChatConversation.DoesNotExist:
        return Response({
            "message": "Conversation not found"
        }, status=404)

    if conversation.conversation_type != "group":
        return Response({
            "message": "This is not a group"
        }, status=400)

    if conversation.created_by_id != logged_user_id:
        return Response({
            "message": "Only group admin can remove members"
        }, status=403)

    user_id = request.data.get("user_id")

    if not user_id:
        return Response({
            "message": "user_id required"
        }, status=400)

    if str(user_id) == str(logged_user_id):
        return Response({
            "message": "Admin cannot remove themselves"
        }, status=400)

    participant = ChatParticipant.objects.filter(
        conversation=conversation,
        user_id=user_id
    ).first()

    if participant is None:
        return Response({
            "message": "User is not a group member"
        }, status=404)

    participant.delete()

    ChatOnline.objects.filter(
        conversation=conversation,
        user_id=user_id
    ).delete()

    return Response({
        "message": "User removed from group successfully",
        "conversation_id": conversation.id,
        "removed_user_id": user_id
    })
