from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Sum, Count
from django.contrib.auth.models import User
from .models import Order, Product, Category, Payment, Notification
from .forms import ProductForm, CategoryForm

@staff_member_required
def admin_dashboard(request):
    # Overall summary numbers
    total_sales = Order.objects.filter(payment_status='Paid').aggregate(Sum('final_amount'))['final_amount__sum'] or 0.00
    active_orders_count = Order.objects.filter(status__in=['Pending', 'Confirmed', 'Shipped']).count()
    total_customers = User.objects.filter(is_staff=False).count()
    low_stock_count = Product.objects.filter(stock__lt=5).count()
    
    # Low-stock products list
    low_stock_products = Product.objects.filter(stock__lt=5).order_by('stock')[:5]
    
    # Recent orders
    recent_orders = Order.objects.order_by('-created_at')[:5]

    # Category stats for pie chart
    category_data = Category.objects.annotate(product_count=Count('products')).values('name', 'product_count')
    category_labels = [c['name'] for c in category_data]
    category_counts = [c['product_count'] for c in category_data]

    # Payment method breakdown
    payment_data = Payment.objects.values('payment_method').annotate(count=Count('id'), total=Sum('amount'))
    payment_labels = [p['payment_method'] for p in payment_data]
    payment_totals = [float(p['total'] or 0) for p in payment_data]

    context = {
        'total_sales': total_sales,
        'active_orders_count': active_orders_count,
        'total_customers': total_customers,
        'low_stock_count': low_stock_count,
        'low_stock_products': low_stock_products,
        'recent_orders': recent_orders,
        'category_labels': category_labels,
        'category_counts': category_counts,
        'payment_labels': payment_labels,
        'payment_totals': payment_totals,
    }
    return render(request, 'admin_dashboard/dashboard.html', context)


@staff_member_required
def admin_products(request):
    products = Product.objects.all().select_related('category').order_by('-created_at')
    return render(request, 'admin_dashboard/products.html', {'products': products})


@staff_member_required
def admin_product_create(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Product added successfully!")
            return redirect('admin_products')
    else:
        form = ProductForm()
    return render(request, 'admin_dashboard/product_form.html', {'form': form, 'title': 'Add New Product'})


@staff_member_required
def admin_product_update(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, "Product updated successfully!")
            return redirect('admin_products')
    else:
        form = ProductForm(instance=product)
    return render(request, 'admin_dashboard/product_form.html', {'form': form, 'title': f'Update Product: {product.name}'})


@staff_member_required
def admin_product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        product.delete()
        messages.success(request, "Product deleted successfully!")
        return redirect('admin_products')
    return render(request, 'admin_dashboard/product_confirm_delete.html', {'product': product})


@staff_member_required
def admin_categories(request):
    categories = Category.objects.all().annotate(product_count=Count('products'))
    return render(request, 'admin_dashboard/categories.html', {'categories': categories})


@staff_member_required
def admin_category_create(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Category created successfully!")
            return redirect('admin_categories')
    else:
        form = CategoryForm()
    return render(request, 'admin_dashboard/category_form.html', {'form': form, 'title': 'Create New Category'})


@staff_member_required
def admin_category_update(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        form = CategoryForm(request.POST, request.FILES, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, "Category updated successfully!")
            return redirect('admin_categories')
    else:
        form = CategoryForm(instance=category)
    return render(request, 'admin_dashboard/category_form.html', {'form': form, 'title': f'Update Category: {category.name}'})


@staff_member_required
def admin_orders(request):
    orders = Order.objects.all().select_related('user').order_by('-created_at')
    return render(request, 'admin_dashboard/orders.html', {'orders': orders})


@staff_member_required
def admin_order_detail(request, pk):
    order = get_object_or_404(Order, pk=pk)
    items = order.items.all().select_related('product')
    
    if request.method == 'POST':
        status = request.POST.get('status')
        tracking_number = request.POST.get('tracking_number')
        
        # Save updates
        order.status = status
        if tracking_number:
            order.tracking_number = tracking_number
        order.save()
        
        # Send user notification
        Notification.objects.create(
            user=order.user,
            title=f"Order status updated: {status}",
            message=f"Your order #{order.order_number} status has been updated to {status}." + 
                    (f" Tracking number: {tracking_number}." if tracking_number else "")
        )
        
        messages.success(request, "Order details updated successfully!")
        return redirect('admin_order_detail', pk=order.pk)

    context = {
        'order': order,
        'items': items,
        'STATUS_CHOICES': Order.STATUS_CHOICES
    }
    return render(request, 'admin_dashboard/order_detail.html', context)
