from django.urls import path
from . import views


urlpatterns = [
    path('', views.SimpleJWTCode.as_view())
]