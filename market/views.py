from django.shortcuts import render, redirect, get_object_or_404
from .models import Product, Order
import requests
from django.conf import settings

def product_list(request):
    products = Product.objects.all()
    cart = request.session.get('cart', {})
    cart_count = sum(cart.values())
    return render(request, 'home.html', {'products': products, 'cart_count': cart_count})

def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    try:
        qty = int(request.POST.get('quantity', 1))
    except (ValueError, TypeError):
        qty = 1
    if qty < 1:
        qty = 1
    cart = request.session.get('cart', {})
    cart[str(product_id)] = cart.get(str(product_id), 0) + qty
    request.session['cart'] = cart
    return redirect('home')

def update_cart(request, product_id):
    cart = request.session.get('cart', {})
    key = str(product_id)
    if key in cart:
        try:
            delta = int(request.POST.get('delta', 0))
        except (ValueError, TypeError):
            delta = 0
        cart[key] += delta
        if cart[key] <= 0:
            del cart[key]
        request.session['cart'] = cart
    return redirect('checkout')

def checkout(request):
    cart = request.session.get('cart', {})
    if not cart:
        return redirect('home')

    products = Product.objects.filter(id__in=cart.keys())

    total_price = 0
    cart_items = []
    for product in products:
        qty = cart[str(product.id)]
        subtotal = product.price * qty
        total_price += subtotal
        cart_items.append({
            'id': product.id,
            'name': product.name,
            'qty': qty,
            'price': product.price,
            'subtotal': subtotal
        })

    if request.method == 'POST':
        full_name = request.POST.get('full_name', 'Telegram User')
        phone = request.POST.get('phone', '')

        order_summary = "\n".join([f"- {item['name']} x{item['qty']} = {item['subtotal']}" for item in cart_items])

        order = Order.objects.create(
            full_name=full_name,
            phone=phone,
            address="LOKATSIYA_KUTILMOQDA",
            products=order_summary,
            total_price=total_price,
            is_sent=False
        )

        request.session['pending_order_id'] = order.id
        del request.session['cart']

        return render(request, 'success_wait_location.html', {'order_id': order.id})

    return render(request, 'checkout.html', {'cart_items': cart_items, 'total_price': total_price})