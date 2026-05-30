from django.contrib import admin
from .models import Doctor, Appointment, Medicine, Order, Message
from .models import Profile

@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ['user', 'specialization', 'hospital_name', 'available_from', 'available_to']

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ['patient', 'doctor', 'date', 'time', 'status']

@admin.register(Medicine)
class MedicineAdmin(admin.ModelAdmin):
    list_display = ['name', 'price', 'stock']

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['user', 'medicine', 'quantity', 'ordered_at']

@admin.register(Message)
class ChatAdmin(admin.ModelAdmin):
    list_display = ['sender', 'receiver', 'timestamp']


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'role']


