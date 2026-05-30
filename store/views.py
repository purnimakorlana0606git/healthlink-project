from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Medicine, CartItem, Order, OrderItem
from decimal import Decimal




def medicine_list(request):

    query = request.GET.get('q')

    medicines = Medicine.objects.all()

    # SEARCH FILTER
    if query:
        medicines = medicines.filter(
            name__icontains=query
        )

    return render(request, 'core/store.html', {
        'medicines': medicines
    })


@login_required
def add_to_cart(request, medicine_id):
    med = get_object_or_404(Medicine, id=medicine_id)
    # if GET -> redirect to medicine list
    if request.method == 'POST' or True:
        cart_item, created = CartItem.objects.get_or_create(user=request.user, medicine=med)
        # if created default quantity=1, else increment
        if not created:
            cart_item.quantity += 1
        cart_item.save()
        messages.success(request, f"Added {med.name} to cart.")
    return redirect('view_cart')


@login_required
def view_cart(request):
    cart_items = CartItem.objects.filter(user=request.user).select_related('medicine')
    total_price = sum((item.get_total_price() for item in cart_items), Decimal('0.00'))
    return render(request, 'store/cart.html', {
        'cart_items': cart_items,
        'total_price': total_price
    })


@login_required
def remove_from_cart(request, cart_item_id):
    item = get_object_or_404(CartItem, id=cart_item_id, user=request.user)
    item.delete()
    messages.success(request, "Item removed from cart.")
    return redirect('view_cart')


@login_required
def change_cart_quantity(request, cart_item_id):
    
    item = get_object_or_404(CartItem, id=cart_item_id, user=request.user)
    if request.method == 'POST':
        try:
            q = int(request.POST.get('quantity', item.quantity))
            if q <= 0:
                item.delete()
            else:
                item.quantity = q
                item.save()
            messages.success(request, "Cart updated.")
        except ValueError:
            messages.error(request, "Invalid quantity.")
    return redirect('view_cart')


@login_required
def place_order(request):
    cart_items = CartItem.objects.filter(user=request.user).select_related('medicine')
    if not cart_items.exists():
        messages.error(request, "Your cart is empty.")
        return redirect('medicine_list')

    if request.method == 'POST':
        shipping_address = request.POST.get('shipping_address', '').strip()
        if not shipping_address:
            messages.error(request, "Please provide shipping address.")
            return redirect('place_order')

        # check stock
        for item in cart_items:
            if item.quantity > item.medicine.quantity:
                messages.error(request, f"Not enough stock for {item.medicine.name}.")
                return redirect('view_cart')

        order = Order.objects.create(user=request.user, shipping_address=shipping_address)

        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                medicine=item.medicine,
                quantity=item.quantity,
                price_at_order=item.medicine.price
            )
            # reduce stock
            item.medicine.quantity -= item.quantity
            item.medicine.save()

        # clear cart
        cart_items.delete()

        messages.success(request, f"Order #{order.id} placed successfully.")
        return redirect('my_orders')

    # GET -> show confirm page
    total_price = sum((item.get_total_price() for item in cart_items), Decimal('0.00'))
    return render(request, 'store/place_order.html', {
        'cart_items': cart_items,
        'total_price': total_price
    })


@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at').prefetch_related('items__medicine')
    return render(request, 'store/my_orders.html', {'orders': orders})


@login_required
def delete_order(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    if order.status == 'Pending':
        # restore stock
        for it in order.items.all():
            med = it.medicine
            med.quantity += it.quantity
            med.save()
        order.delete()
        messages.success(request, "Order cancelled and stock restored.")
    else:
        messages.error(request, "Cannot cancel an order that's already processed.")
    return redirect('my_orders')