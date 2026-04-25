from django.urls import path
from . import views

urlpatterns = [
    path('studio/', views.stream_studio, name='stream_studio'),
    path('studio/<uuid:stream_id>/', views.stream_studio, name='stream_studio_detail'),
    path('go-live/', views.go_live, name='go_live'),
    path('<uuid:stream_id>/end/', views.end_stream, name='end_stream'),
    path('browse/', views.browse, name='browse'),
    path('<uuid:stream_id>/', views.stream_detail, name='stream_detail'),
]
