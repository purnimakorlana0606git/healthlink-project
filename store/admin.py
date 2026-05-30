from django.contrib import admin
from .models import Medicine, CartItem, Order, OrderItem

@admin.register(Medicine)
class MedicineAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'quantity')

@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('user', 'medicine', 'quantity')

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    readonly_fields = ('medicine', 'quantity', 'price_at_order')
    can_delete = False
    extra = 0

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'status', 'created_at')
    list_filter = ('status',)
    inlines = [OrderItemInline]