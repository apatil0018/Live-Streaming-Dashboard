from django.urls import path
from . import views
urlpatterns = [
    path('', views.ticket_list, name='ticket_list'),
    path('create/', views.create_ticket, name='create_ticket'),
    path('<uuid:ticket_id>/', views.ticket_detail, name='ticket_detail'),
    path('<uuid:ticket_id>/reply/', views.add_reply, name='add_reply'),
]
