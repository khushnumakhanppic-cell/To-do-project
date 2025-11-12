# todoapp/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('upload-avatar/', views.upload_avatar, name='upload_avatar'),
]
