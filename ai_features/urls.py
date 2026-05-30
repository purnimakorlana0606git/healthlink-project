from django.urls import path
from . import views
urlpatterns=[
    path('upload-prescription/',views.upload_prescription,name='upload_prescription'),
    path('chatbot/', views.chatbot, name='chatbot'),
]