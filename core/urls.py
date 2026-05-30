from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('doctor_dashboard/', views.doctor_dashboard, name='doctor_dashboard'),
    path('user_dashboard/', views.user_dashboard, name='user_dashboard'),
    path('book/', views.book_appointment, name='book_appointment'),
    path('chat/', views.chat, name='chat'),
    path('store/', views.store, name='store'),
    path('cart/', views.cart, name='cart'),
    path('users/',views.user_list,name='user_list'),
    path('test_template/',views.test_template,name='test_template'),
    
    path('chat/<str:username>/',views.chat_view,name='chat'),

    path('store/add/<int:med_id>/', views.add_to_cart, name='add_to_cart'),  


]