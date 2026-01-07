from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.company_register, name='company_register'),
    path('login/', views.company_login, name='company_login'),
    path('logout/', views.company_logout, name='company_logout'),
    path('dashboard/', views.company_dashboard, name='company_dashboard'),
]
