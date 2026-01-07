from django.urls import path
from . import views_frontend

urlpatterns = [
    path('', views_frontend.home_page, name='home'),
]

