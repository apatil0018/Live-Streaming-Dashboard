from django.urls import path
from . import views
urlpatterns = [
    path('<uuid:stream_id>/history/', views.chat_history, name='chat_history'),
]
