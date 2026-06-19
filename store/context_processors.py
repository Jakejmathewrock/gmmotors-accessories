from .models import Category, Cart, Notification

def global_context(request):
    categories = Category.objects.all()
    cart_count = 0
    notifications_count = 0
    unread_notifications = []

    if request.user.is_authenticated:
        # Get cart count
        cart, created = Cart.objects.get_or_create(user=request.user)
        cart_count = cart.total_items
        
        # Get notifications
        notifications_qs = Notification.objects.filter(user=request.user, is_read=False).order_by('-created_at')
        notifications_count = notifications_qs.count()
        unread_notifications = notifications_qs[:5]

    return {
        'global_categories': categories,
        'global_cart_count': cart_count,
        'global_notifications_count': notifications_count,
        'global_unread_notifications': unread_notifications,
    }
