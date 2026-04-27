from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.user_login, name='login'),
    path('register/', views.user_register, name='register'),
    path('logout/', views.user_logout, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('add/', views.add_complaint, name='add'),
    path('update/<int:id>/', views.update_status, name='update'),
    path('delete/<int:id>/', views.delete_complaint, name='delete'),
]

