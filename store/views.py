import uuid
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.db.models import Q, Avg
from django.contrib.auth.models import User
from .models import (
    Category, Product, ProductImage, Review, Cart, CartItem, 
    Wishlist, Order, OrderItem, Payment, Notification
)
from .forms import (
    UserRegistrationForm, LoginForm, UserUpdateForm, ProfileUpdateForm,
    ReviewForm, CheckoutForm
)

def home(request):
    categories = Category.objects.all()[:6]
    featured_products = Product.objects.filter(is_featured=True, is_active=True)[:8]
    latest_products = Product.objects.filter(is_active=True).order_by('-created_at')[:4]
    reviews = Review.objects.select_related('user', 'product').order_by('-created_at')[:3]
    
    # Calculate coupon or active discount banner
    banner_discount = {
        'code': 'DRIVE20',
        'percentage': 20,
        'tagline': 'GEAR UP FOR THE ROAD'
    }

    context = {
        'categories': categories,
        'featured_products': featured_products,
        'latest_products': latest_products,
        'reviews': reviews,
        'banner_discount': banner_discount
    }
    return render(request, 'store/home.html', context)


def product_list(request):
    products = Product.objects.filter(is_active=True)
    categories = Category.objects.all()
    
    # Search
    query = request.GET.get('q')
    if query:
        products = products.filter(
            Q(name__icontains=query) | 
            Q(description__icontains=query) | 
            Q(sku__icontains=query)
        )
        
    # Filter by Category
    category_slug = request.GET.get('category')
    selected_category = None
    if category_slug:
        selected_category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=selected_category)
        
    # Sort
    sort = request.GET.get('sort')
    if sort == 'price_asc':
        products = products.order_by('price')
    elif sort == 'price_desc':
        # Handles discount price sorting too
        products = products.order_by('-price')
    elif sort == 'latest':
        products = products.order_by('-created_at')

    context = {
        'products': products,
        'categories': categories,
        'selected_category': selected_category,
        'sort': sort,
        'q': query
    }
    return render(request, 'store/product_list.html', context)


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    reviews = product.reviews.all().order_by('-created_at')
    average_rating = reviews.aggregate(Avg('rating'))['rating__avg'] or 5.0
    
    # Check if user already reviewed
    already_reviewed = False
    if request.user.is_authenticated:
        already_reviewed = Review.objects.filter(product=product, user=request.user).exists()

    # Handle review submission
    if request.method == 'POST':
        if not request.user.is_authenticated:
            messages.error(request, "You must be logged in to post a review.")
            return redirect('login')
            
        review_form = ReviewForm(request.POST)
        if review_form.is_valid():
            review = review_form.save(commit=False)
            review.product = product
            review.user = request.user
            review.save()
            messages.success(request, "Review submitted successfully!")
            
            # Send admin notification if wanted, or just standard notifications
            return redirect('product_detail', slug=product.slug)
    else:
        review_form = ReviewForm()

    # Check if in user wishlist
    in_wishlist = False
    if request.user.is_authenticated:
        in_wishlist = Wishlist.objects.filter(user=request.user, products=product).exists()

    # Get related products in same category
    related_products = Product.objects.filter(category=product.category, is_active=True).exclude(id=product.id)[:4]

    context = {
        'product': product,
        'reviews': reviews,
        'average_rating': average_rating,
        'review_form': review_form,
        'already_reviewed': already_reviewed,
        'in_wishlist': in_wishlist,
        'related_products': related_products
    }
    return render(request, 'store/product_detail.html', context)


def register_user(request):
    if request.user.is_authenticated:
        return redirect('home')
        
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            
            # Create default empty wishlist
            Wishlist.objects.create(user=user)
            
            # Create user cart
            Cart.objects.create(user=user)

            # Create welcome notification
            Notification.objects.create(
                user=user,
                title="Welcome to GM Motors!",
                message="Explore our collection of premium automotive accessories. Go to Shop to get started!"
            )

            messages.success(request, "Registration successful! You can now log in.")
            return redirect('login')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = UserRegistrationForm()
        
    return render(request, 'store/register.html', {'form': form})


def login_user(request):
    if request.user.is_authenticated:
        return redirect('home')
        
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user is not None:
                auth_login(request, user)
                # Create cart or wishlist if they don't exist
                Cart.objects.get_or_create(user=user)
                Wishlist.objects.get_or_create(user=user)
                messages.success(request, f"Welcome back, {username}!")
                return redirect('home')
            else:
                messages.error(request, "Invalid username or password.")
        else:
            messages.error(request, "Invalid input form.")
    else:
        form = LoginForm()
        
    return render(request, 'store/login.html', {'form': form})


@login_required
def profile(request):
    user_form = UserUpdateForm(instance=request.user)
    profile_form = ProfileUpdateForm(instance=request.user.profile)
    
    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user.profile)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, "Profile updated successfully!")
            return redirect('profile')
        else:
            messages.error(request, "Error updating profile. Please fix errors.")

    return render(request, 'store/profile.html', {
        'user_form': user_form,
        'profile_form': profile_form
    })


@login_required
def cart(request):
    cart_obj, created = Cart.objects.get_or_create(user=request.user)
    items = cart_obj.items.all().select_related('product')
    
    # Calculate order values (mock tax/shipment)
    subtotal = cart_obj.total_price
    shipping_cost = 0.00 if subtotal > 2000 or subtotal == 0 else 150.00
    tax = float(subtotal) * 0.18 # 18% GST standard in India
    total = float(subtotal) + shipping_cost + tax

    context = {
        'cart': cart_obj,
        'items': items,
        'subtotal': subtotal,
        'shipping_cost': shipping_cost,
        'tax': tax,
        'total': total
    }
    return render(request, 'store/cart.html', context)


@login_required
def add_to_cart_ajax(request):
    if request.method == 'POST':
        product_id = request.POST.get('product_id')
        quantity = int(request.POST.get('quantity', 1))
        
        product = get_object_or_404(Product, id=product_id)
        if product.stock < quantity:
            return JsonResponse({'success': False, 'message': f'Only {product.stock} units available in stock.'})

        user_cart, created = Cart.objects.get_or_create(user=request.user)
        cart_item, item_created = CartItem.objects.get_or_create(cart=user_cart, product=product)
        
        if not item_created:
            new_qty = cart_item.quantity + quantity
            if product.stock < new_qty:
                return JsonResponse({'success': False, 'message': f'Cannot add more items. Stock limit reached.'})
            cart_item.quantity = new_qty
        else:
            cart_item.quantity = quantity
            
        cart_item.save()
        
        return JsonResponse({
            'success': True,
            'message': f'{product.name} added to cart!',
            'cart_count': user_cart.total_items
        })
    return JsonResponse({'success': False, 'message': 'Invalid Request'})


@login_required
def remove_from_cart(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    name = cart_item.product.name
    cart_item.delete()
    messages.success(request, f"{name} removed from your cart.")
    return redirect('cart')


@login_required
def update_cart_quantity(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    action = request.GET.get('action')
    
    if action == 'increase':
        if cart_item.product.stock > cart_item.quantity:
            cart_item.quantity += 1
            cart_item.save()
        else:
            messages.warning(request, f"Cannot increase quantity. Out of stock.")
    elif action == 'decrease':
        if cart_item.quantity > 1:
            cart_item.quantity -= 1
            cart_item.save()
        else:
            cart_item.delete()
            messages.info(request, f"Item removed from cart.")
            
    return redirect('cart')


@login_required
def wishlist(request):
    wishlist_obj, created = Wishlist.objects.get_or_create(user=request.user)
    products = wishlist_obj.products.all()
    return render(request, 'store/wishlist.html', {'products': products})


@login_required
def toggle_wishlist_ajax(request):
    if request.method == 'POST':
        product_id = request.POST.get('product_id')
        product = get_object_or_404(Product, id=product_id)
        user_wishlist, created = Wishlist.objects.get_or_create(user=request.user)
        
        in_wishlist = False
        if user_wishlist.products.filter(id=product.id).exists():
            user_wishlist.products.remove(product)
            msg = f"{product.name} removed from Wishlist."
        else:
            user_wishlist.products.add(product)
            msg = f"{product.name} added to Wishlist!"
            in_wishlist = True
            
        return JsonResponse({
            'success': True,
            'message': msg,
            'in_wishlist': in_wishlist
        })
    return JsonResponse({'success': False, 'message': 'Invalid Request'})


@login_required
def notifications_list(request):
    notifications = Notification.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'store/notifications.html', {'notifications': notifications})


@login_required
def mark_notifications_read(request):
    Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    messages.success(request, "All notifications marked as read.")
    return redirect(request.META.get('HTTP_REFERER', 'home'))


@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'store/order_history.html', {'orders': orders})


@login_required
def order_detail(request, order_number):
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    items = order.items.all().select_related('product')
    
    # Custom timeline steps mapping
    steps = ['Pending', 'Confirmed', 'Shipped', 'Delivered']
    
    context = {
        'order': order,
        'items': items,
        'steps': steps
    }
    return render(request, 'store/order_detail.html', context)


@login_required
def checkout(request):
    cart_obj, created = Cart.objects.get_or_create(user=request.user)
    items = cart_obj.items.all()
    if not items:
        messages.warning(request, "Your cart is empty.")
        return redirect('cart')

    subtotal = cart_obj.total_price
    shipping_cost = 0.00 if subtotal > 2000 else 150.00
    tax = float(subtotal) * 0.18
    total = float(subtotal) + shipping_cost + tax

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.user = request.user
            order.order_number = f"GM{uuid.uuid4().hex[:8].upper()}"
            order.total_amount = subtotal
            
            # Simulated promo discount code
            promo_code = request.POST.get('promo_code', '').strip()
            discount = 0.0
            if promo_code.upper() == 'DRIVE20':
                discount = float(subtotal) * 0.20
                order.discount_amount = discount
                
            order.final_amount = total - discount
            order.save()

            # Save order items
            for item in items:
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    price=item.product.get_price,
                    quantity=item.quantity
                )

            # Redirect to payment page
            return redirect('payment_view', order_number=order.order_number)
        else:
            messages.error(request, "Error placing order. Please check shipping details.")
    else:
        # Prepopulate profile details if they exist
        profile = request.user.profile
        form = CheckoutForm(initial={
            'shipping_name': f"{request.user.first_name} {request.user.last_name}".strip() or request.user.username,
            'shipping_phone': profile.phone,
            'shipping_address': profile.address,
            'shipping_city': profile.city,
            'shipping_state': profile.state,
            'shipping_zip_code': profile.zip_code,
            'shipping_country': profile.country,
        })

    context = {
        'form': form,
        'cart': cart_obj,
        'items': items,
        'subtotal': subtotal,
        'shipping_cost': shipping_cost,
        'tax': tax,
        'total': total
    }
    return render(request, 'store/checkout.html', context)


@login_required
def payment_view(request, order_number):
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    if order.payment_status == 'Paid':
        messages.warning(request, "This order is already paid.")
        return redirect('order_detail', order_number=order.order_number)

    context = {
        'order': order,
        'upi_ref_id': f"upi-{uuid.uuid4().hex[:12].lower()}"
    }
    return render(request, 'store/payment.html', context)


@login_required
def payment_success(request, order_number):
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    if order.payment_status == 'Paid':
        return redirect('order_detail', order_number=order.order_number)

    payment_method = request.GET.get('method', 'Razorpay')
    transaction_id = request.GET.get('transaction_id', f"pay_{uuid.uuid4().hex[:14]}")

    # Mark Paid
    order.payment_status = 'Paid'
    order.status = 'Confirmed'
    order.save()

    # Create Payment record
    Payment.objects.create(
        order=order,
        payment_method=payment_method,
        transaction_id=transaction_id,
        amount=order.final_amount,
        status='Success'
    )

    # Reduce inventory stock of items
    for item in order.items.all():
        if item.product:
            item.product.stock = max(0, item.product.stock - item.quantity)
            item.product.save()

    # Empty user's cart
    cart_obj, created = Cart.objects.get_or_create(user=request.user)
    cart_obj.items.all().delete()

    # Create notification
    Notification.objects.create(
        user=request.user,
        title="Payment Success & Order Confirmed!",
        message=f"Thank you for your payment of ₹{order.final_amount}. Your order #{order.order_number} has been confirmed and is being processed."
    )

    messages.success(request, "Payment successful! Your order has been placed.")
    return redirect('order_detail', order_number=order.order_number)


@login_required
def generate_pdf_invoice(request, order_number):
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    if order.payment_status != 'Paid':
        messages.error(request, "Invoice is only available for paid orders.")
        return redirect('order_detail', order_number=order.order_number)

    from django.http import FileResponse
    from .utils import generate_invoice_pdf

    pdf_buffer = generate_invoice_pdf(order)
    return FileResponse(pdf_buffer, as_attachment=True, filename=f"invoice_{order.order_number}.pdf")
