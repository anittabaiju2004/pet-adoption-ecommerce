from .models import OutOfStockNotification, Notification

def notification_count(request):
    admin_count = OutOfStockNotification.objects.filter(is_read=False).count()

    user_count = 0
    user_id = request.session.get("user_id")

    if user_id:
        user_count = Notification.objects.filter(
            user_id=user_id,
            is_read=False
        ).count()

    return {
        'admin_unread_count': admin_count,
        'user_unread_count': user_count
    }