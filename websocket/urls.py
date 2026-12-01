from django.urls import path
from .views import create_room,get_rooms,get_room,update_room,delete_room

urlpatterns = [
    path("create-room/", create_room),
    path("get-room/",get_rooms),
    path("room/<int:room_id>/", get_room),
    path("room/<int:room_id>/update/", update_room),
    path("room/<int:room_id>/delete/", delete_room),

]