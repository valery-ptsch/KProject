from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('confirm-registration/', views.confirm_registration, name='confirm_registration'),
    path('login/', views.custom_login, name='login'),
    path('login-with-code/', views.login_with_code, name='login_with_code'),
    path('logout/', views.custom_logout, name='logout'),
    path('post/new/', views.post_create, name='post_create'),
    path('post/<int:pk>/', views.post_detail, name='post_detail'),
    path('post/<int:pk>/edit/', views.post_edit, name='post_edit'),
    path('private-office/', views.private_office, name='private_office'),
    path('reply/<int:pk>/accept/', views.reply_accept, name='reply_accept'),
    path('reply/<int:pk>/delete/', views.reply_delete, name='reply_delete'),
    path('newsletter/new/', views.newsletter_create, name='newsletter_create'),
]