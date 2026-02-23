# views.py
from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
import os
from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from .models import FoodItem 
from .models import CartItem
from .models import Order
from django.contrib.auth.decorators import login_required
from datetime import timedelta

# Simulated cart storage (to be replaced with DB model in production)
user_cart = {}


def register_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        password1 = request.POST['password1']
        password2 = request.POST['password2']

        if password1 != password2:
            messages.error(request, "Passwords do not match.")
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect('register')

        user = User.objects.create_user(username=username, email=email, password=password1)
        user.save()
        messages.success(request, "Account created!")
        return redirect('login')

    return render(request, 'accounts/register.html')


def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid credentials.")
            return redirect('login')

    return render(request, 'accounts/login.html')


def logout_view(request):
    logout(request)
    return redirect('login')


def dashboard(request):
    if not request.user.is_authenticated:
        return redirect('login')
    return render(request, 'accounts/dashboard.html')


def home(request):
    image_folder = os.path.join(settings.BASE_DIR, 'accounts/static/accounts/images')

    # Ensure the directory exists
    if not os.path.exists(image_folder):
        os.makedirs(image_folder)

    image_list = [
        f for f in os.listdir(image_folder)
        if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))
    ]

    return render(request, 'accounts/home.html', {'image_list': image_list})

@login_required
def add_to_cart(request):
    if request.method == 'POST':
        image_name = request.POST.get('item_name')
        item, created = CartItem.objects.get_or_create(user=request.user, image_name=image_name)
        if not created:
            item.quantity += 1
        item.save()
    return redirect('home')

@login_required
def cart_view(request):
    cart_items = CartItem.objects.filter(user=request.user)
    cart_data = []
    total = 0

    for item in cart_items:
        item_total = item.quantity * 100  # replace 100 with actual price logic if you have one
        total += item_total
        cart_data.append({
            'item': {
                'name': item.image_name.split('.')[0].capitalize(),
                'image': item.image_url(),
                'price': 100,  # static price, replace as needed
            },
            'quantity': item.quantity,
            'total': item_total,
            'id': item.id
        })

    return render(request, 'accounts/cart.html', {'cart_items': cart_data, 'total': total})

def change_quantity(request, item_id, action):
    cart = request.session.get('cart', {})
    item_id = str(item_id)

    if item_id in cart:
        if action == 'increase':
            cart[item_id]['quantity'] += 1
        elif action == 'decrease' and cart[item_id]['quantity'] > 1:
            cart[item_id]['quantity'] -= 1
        else:
            cart.pop(item_id)  # remove if quantity goes to 0
    request.session['cart'] = cart
    return redirect('cart')

def remove_from_cart(request, item_id):
    cart = request.session.get('cart', {})
    item_id = str(item_id)
    if item_id in cart:
        del cart[item_id]
    request.session['cart'] = cart
    return redirect('cart')

def about_view(request):
    return render(request, 'accounts/about.html')

def contact_view(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        query = request.POST.get('query')
        # Optional: store in DB or send email
        print(f"Query from {name} ({email}): {query}")
        messages.success(request, "Thanks! We’ve received your message.")
        return redirect('contact')  # redirect to the same page after post

    return render(request, 'accounts/contact.html')

@login_required
def orders_view(request):
    orders = Order.objects.filter(user=request.user).order_by('-timestamp')
    return render(request, 'accounts/orders.html', {'orders': orders})

@login_required
def order_again_view(request, order_id):
    from .models import Order
    original_order = Order.objects.get(id=order_id, user=request.user)
    
    # Create a duplicate order
    Order.objects.create(
        user=request.user,
        item_name=original_order.item_name,
        description=original_order.description,
        image=original_order.image,
        price=original_order.price,
    )
    return redirect('orders')

@login_required
def order_now(request):
    if request.method == 'POST':
        food_name = request.POST.get('food_name')
        price = request.POST.get('price')
        description = request.POST.get('description')
        # Optionally use request.FILES for food_image

        order = Order.objects.create(
            user=request.user,
            food_name=food_name,
            price=price,
            description=description,
            estimated_delivery=timedelta(minutes=30)
        )
        return render(request, 'accounts/order_success.html', {'order': order})
    
        # Sample data (replace with real context or product query)
    context = {
        'food_name': 'Delicious Paneer Biryani',
        'price': 199,
        'description': 'Aromatic basmati rice cooked with paneer and spices.',
        'image': 'accounts/images/sample.jpg'
    }
    return render(request, 'accounts/ordernow.html', context)