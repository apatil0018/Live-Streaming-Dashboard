from django.urls import path
from . import views
urlpatterns = [
    path('', views.analytics_dashboard, name='analytics'),
    path('stream/<uuid:stream_id>/', views.stream_analytics, name='stream_analytics'),
]
