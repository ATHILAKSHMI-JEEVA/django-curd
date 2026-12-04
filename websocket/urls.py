
from django.urls import path

from .views import (
    create_user,
    login_user,
    create_private_chat,
    create_group_chat,
    get_conversation,
    get_messages,
    update_group_name,
    remove_group_member
)

urlpatterns = [
    path("create-user/", create_user),
    path("login/", login_user),
    path("create-private-chat/", create_private_chat),
    path("create-group-chat/", create_group_chat),
    path("conversation/<int:conversation_id>/", get_conversation),
    path("conversation/<int:conversation_id>/messages/", get_messages),
    path("group/<int:conversation_id>/update-group-name/", update_group_name),
    path("group/<int:conversation_id>/remove-member/", remove_group_member),
]
