from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import ChatRoom

@api_view(['POST'])
def create_room(request):
    room_name=request.data.get("room_name")
    room=ChatRoom.objects.create(room_name=room_name)
    return Response({
        "message":"room created successfully",
        "room_id":room.id,
        "room_name":room.room_name
    })

@api_view(["GET"])
def get_rooms(request):

    rooms = ChatRoom.objects.all()

    data = []

    for room in rooms:
        data.append({
            "id": room.id,
            "room_name": room.room_name
        })

    return Response(data)

@api_view(["GET"])
def get_room(request, room_id):

    try:
        room = ChatRoom.objects.get(id=room_id)

    except ChatRoom.DoesNotExist:
        return Response({
            "message": "Room not found"
        }, status=404)

    return Response({
        "id": room.id,
        "room_name": room.room_name
    })

@api_view(["PUT"])
def update_room(request, room_id):

    try:
        room = ChatRoom.objects.get(id=room_id)

    except ChatRoom.DoesNotExist:
        return Response({
            "message": "Room not found"
        }, status=404)

    room_name = request.data.get("room_name")

    room.room_name = room_name
    room.save()

    return Response({
        "message": "Room updated successfully",
        "id": room.id,
        "room_name": room.room_name
    })

@api_view(["DELETE"])
def delete_room(request, room_id):

    try:
        room = ChatRoom.objects.get(id=room_id)

    except ChatRoom.DoesNotExist:
        return Response({
            "message": "Room not found"
        }, status=404)

    room.delete()

    return Response({
        "message": "Room deleted successfully"
    })