from django.urls import path
from . import views

app_name = 'analytics_app'

urlpatterns = [
    path('', views.analytics_view, name='analytics'),
    path('ai/', views.ai_view, name='ai'),
]
