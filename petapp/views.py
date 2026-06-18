from django.shortcuts import get_object_or_404, render,redirect
from .models import *
from django.contrib import messages
# Create your views here.
      
from django.shortcuts import render
from .models import Pet, Product, AdoptionRequest

def index(request):
    # Real counts from database
   
    pets_adopted   = Pet.objects.filter(is_adopted=True).count()
    total_products = Product.objects.count()
    total_users    = AdoptionRequest.objects.values('user').distinct().count()  # users who adopted

    context = {
        'pets_adopted':   pets_adopted,
        'total_products': total_products,
        'total_users':    total_users,
    }
    return render(request, 'index.html', context)

def about(request):
    return render(request, "about.html")



from django.contrib import messages
from django.shortcuts import render, redirect
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.contrib.auth.hashers import make_password
import re

def register(request):
    if request.method == "POST":
        name = request.POST.get("name").strip()
        email = request.POST.get("email").strip()
        phone = request.POST.get("phone").strip()
        password = request.POST.get("password").strip()
        address = request.POST.get("address").strip()

        # 🔴 VALIDATIONS

        # Name
        if len(name) < 3:
            messages.error(request, "Name must be at least 3 characters")
            return redirect("register")

        # Email
        try:
            validate_email(email)
        except ValidationError:
            messages.error(request, "Invalid email address")
            return redirect("register")

        if tbl_User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered!")
            return redirect("register")

        # Phone (India format)
        if not re.match(r'^[6-9]\d{9}$', phone):
            messages.error(request, "Enter valid 10-digit phone number")
            return redirect("register")

        # Password (Strong)
        if len(password) < 8:
            messages.error(request, "Password must be at least 8 characters")
            return redirect("register")

        if not re.search(r'[A-Z]', password):
            messages.error(request, "Password must contain at least 1 uppercase letter")
            return redirect("register")

        if not re.search(r'[0-9]', password):
            messages.error(request, "Password must contain at least 1 number")
            return redirect("register")

        if not re.search(r'[^A-Za-z0-9]', password):
            messages.error(request, "Password must contain at least 1 special character")
            return redirect("register")

        # Address
        if len(address) < 10:
            messages.error(request, "Address is too short")
            return redirect("register")

        # ✅ SAVE (hashed password)
        tbl_User.objects.create(
            name=name,
            email=email,
            phone=phone,
            password=make_password(password),  # 🔐 IMPORTANT
            address=address
        )

        messages.success(request, "Registration successful! Please login.")
        return redirect("login")

    return render(request, "register.html")
    
from django.contrib.auth.hashers import check_password

def login(request):
    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")

        admin = Admin.objects.filter(email=email).first()
        if admin and admin.password == password:
            request.session["admin_id"] = admin.id
            request.session["is_admin"] = True
            return redirect("admin_index")

        user = tbl_User.objects.filter(email=email).first()
        if user and check_password(password, user.password):  # 🔐 FIXED
            request.session["user_id"] = user.id
            request.session["is_admin"] = False
            return redirect("user_index")

        messages.error(request, "Invalid email or password")
        return redirect("login")

    return render(request, "login.html")


def logout(request):

    messages.success(request, "You have been logged out.")

    request.session.flush()

    return redirect("login")




#Admin Side

from .models import OutOfStockNotification
from django.shortcuts import render
from .models import *
from django.utils.timezone import now
from datetime import timedelta

def admin_index(request):
    # 📊 Total counts
    total_pets = Pet.objects.count()
    total_users = tbl_User.objects.count()
    pending_adoptions = AdoptionRequest.objects.filter(status="Pending").count()
    total_orders = Order.objects.count()

    # 📅 Current month filter
    current_month = now().month
    current_year = now().year

    # 🆕 New this month
    new_pets = Pet.objects.filter(
        created_at__month=current_month,
        created_at__year=current_year
    ).count()

    new_users = tbl_User.objects.filter(
        created_at__month=current_month,
        created_at__year=current_year
    ).count()

    new_orders = Order.objects.filter(
        created_at__month=current_month,
        created_at__year=current_year
    ).count()

    context = {
        'total_pets': total_pets,
        'total_users': total_users,
        'pending_adoptions': pending_adoptions,
        'total_orders': total_orders,
        'new_pets': new_pets,
        'new_users': new_users,
        'new_orders': new_orders,
    }

    return render(request, 'admin/admin_index.html', context)

def admin_about(request):
    return render(request, 'admin/admin_about.html')

from django.shortcuts import render, redirect, get_object_or_404
from .models import PetCategory


# View all categories
def manage_pet_categories(request):
    categories = PetCategory.objects.all()
    return render(request, "admin/manage_pet_categories.html", {"categories": categories})


# Add category
def add_pet_category(request):
    if request.method == "POST":
        name = request.POST.get("name")
        description = request.POST.get("description")

        PetCategory.objects.create(
            name=name,
            description=description
        )
        return redirect("manage_pet_categories")

    return redirect("manage_pet_categories")


# Delete category
def delete_pet_category(request, id):
    category = get_object_or_404(PetCategory, id=id)
    category.delete()
    return redirect("manage_pet_categories")


# Edit category
def edit_pet_category(request, id):
    category = get_object_or_404(PetCategory, id=id)

    if request.method == "POST":
        category.name = request.POST.get("name")
        category.description = request.POST.get("description")
        category.save()
        return redirect("manage_pet_categories")

    return render(request, "admin/edit_pet_category.html", {"category": category})


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Pet, PetCategory, PetImage


# ===============================
# ADD PET
# ===============================
def add_pet(request):

    categories = PetCategory.objects.all()

    if request.method == "POST":

        name = request.POST.get("name")
        category_id = request.POST.get("category")
        age = request.POST.get("age")
        breed = request.POST.get("breed")
        description = request.POST.get("description")

        food = request.POST.get("food")
        vaccination = request.POST.get("vaccination")

        vaccinated = request.POST.get("vaccinated") == "True"

        vaccination_date = request.POST.get("vaccination_date")
        price = request.POST.get("price")

        # ⭐ FIX HERE
        if vaccination_date == "":
            vaccination_date = None

        category = PetCategory.objects.get(id=category_id)

        pet = Pet.objects.create(
            name=name,
            category=category,
            age=age,
            breed=breed,
            description=description,
            food=food,
            vaccination=vaccination,
            vaccinated=vaccinated,
            vaccination_date=vaccination_date,
            price=price
        )

        images = request.FILES.getlist("images")

        for img in images:
            PetImage.objects.create(
                pet=pet,
                image=img
            )

        messages.success(request, "Pet added successfully!")
        return redirect("pet_list")

    return render(request, "admin/add_pet.html", {"categories": categories})
# ===============================
# PET LIST + SEARCH
# ===============================

def pet_list(request):

    pets = Pet.objects.all()
    categories = PetCategory.objects.all()

    search = request.GET.get("search")
    category = request.GET.get("category")
    breed = request.GET.get("breed")
    status = request.GET.get("status")

    if search:
        pets = pets.filter(name__icontains=search)

    if category:
        pets = pets.filter(category_id=category)

    if breed:
        pets = pets.filter(breed__icontains=breed)

    if status == "True":
        pets = pets.filter(is_adopted=True)

    if status == "False":
        pets = pets.filter(is_adopted=False)

    context = {
        "pets": pets,
        "categories": categories
    }

    return render(request, "admin/pet_list.html", context)


# ===============================
# EDIT PET
# ===============================

def edit_pet(request, id):

    pet = get_object_or_404(Pet, id=id)

    if request.method == "POST":

        pet.name = request.POST.get("name")
        pet.age = request.POST.get("age")
        pet.breed = request.POST.get("breed")
        pet.description = request.POST.get("description")

        pet.food = request.POST.get("food")
        pet.vaccination = request.POST.get("vaccination")

        pet.vaccinated = request.POST.get("vaccinated") == "True"

        vaccination_date = request.POST.get("vaccination_date")
        price = request.POST.get("price")

        if vaccination_date:
            pet.vaccination_date = vaccination_date
        else:
            pet.vaccination_date = None

        pet.price = price
        pet.save()

        # Upload new images
        images = request.FILES.getlist("images")

        for img in images:
            PetImage.objects.create(
                pet=pet,
                image=img
            )

        messages.success(request, "Pet updated successfully!")
        return redirect("pet_list")

    return render(request, "admin/edit_pet.html", {"pet": pet})


# ===============================
# DELETE PET
# ===============================

def delete_pet(request, id):

    pet = get_object_or_404(Pet, id=id)

    pet.delete()

    messages.success(request, "Pet deleted successfully!")

    return redirect("pet_list")









from django.shortcuts import render, redirect, get_object_or_404
from .models import tbl_User


from django.shortcuts import render, redirect, get_object_or_404
from .models import tbl_User
from django.core.paginator import Paginator
from django.db.models import Q

def view_users(request):

    search_query = request.GET.get('search', '')

    # 🔍 Search filter
    users_list = tbl_User.objects.all().order_by('-id')

    if search_query:
        users_list = users_list.filter(
            Q(name__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(phone__icontains=search_query)
        )

    # 📄 Pagination
    paginator = Paginator(users_list, 10)  # 10 users per page
    page = request.GET.get('page')
    users = paginator.get_page(page)

    # 📊 Counts
    total_users = tbl_User.objects.count()
    active_users = tbl_User.objects.filter(status="not_blocked").count()
    blocked_users = tbl_User.objects.filter(status="blocked").count()

    context = {
        'users': users,
        'total_users': total_users,
        'active_users': active_users,
        'blocked_users': blocked_users,
        'search_query': search_query,
    }

    return render(request, "admin/view_users.html", context)

def toggle_user_status(request, id):

    user = get_object_or_404(tbl_User, id=id)

    user.status = "blocked" if user.status == "not_blocked" else "not_blocked"
    user.save()

    return redirect("view_users")



from .models import AdoptionRequest

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.utils.timezone import now
from .models import AdoptionRequest, Notification


def admin_adoption_requests(request):

    requests = AdoptionRequest.objects.select_related("pet", "user").order_by("-request_date")

    # ✅ ADD THESE COUNTS
    total_requests = requests.count()
    pending_count = requests.filter(status="Pending").count()
    approved_count = requests.filter(status="Approved").count()
    rejected_count = requests.filter(status="Rejected").count()

    return render(request, "admin/adoption_requests.html", {
        "requests": requests,
        "total_requests": total_requests,
        "pending_count": pending_count,
        "approved_count": approved_count,
        "rejected_count": rejected_count,
    })

def approve_adoption(request, id):

    adoption = get_object_or_404(AdoptionRequest, id=id)

    if adoption.status != "Pending":
        messages.warning(request, "Already processed")
        return redirect("admin_adoption_requests")

    adoption.status = "Approved"
    adoption.save()

    pet = adoption.pet
    pet.is_adopted = True
    pet.save()

    Notification.objects.create(
        user=adoption.user,
        message=f"Congratulations! Your adoption request for {pet.name} has been approved."
    )

    messages.success(request, "Adoption request approved")

    return redirect("admin_adoption_requests")

def reject_adoption(request, id):

    adoption = get_object_or_404(AdoptionRequest, id=id)

    if request.method == "POST":
        reason = request.POST.get("reject_reason")  # ✅ FIXED

        adoption.status = "Rejected"
        adoption.reject_reason = reason
        adoption.save()

        Notification.objects.create(
            user=adoption.user,
            message=f"Your adoption request for {adoption.pet.name} was rejected. Reason: {reason}"
        )

        messages.success(request, "Adoption request rejected")

        return redirect("admin_adoption_requests")

    return render(request, "admin/reject_reason.html", {"adoption": adoption})
from django.db.models import Count, Avg, Q

def admin_feedbacks(request):

    feedbacks = Feedback.objects.select_related("user").order_by("-created_at")

    # ✅ Total feedbacks
    total_feedbacks = feedbacks.count()

    # ✅ Replied count (reply is not null and not empty)
    replied_count = feedbacks.filter(
        Q(reply__isnull=False) & ~Q(reply="")
    ).count()

    # ✅ Pending replies
    pending_reply_count = feedbacks.filter(
        Q(reply__isnull=True) | Q(reply="")
    ).count()

    # ✅ Average rating
    avg_rating = feedbacks.aggregate(avg=Avg("rating"))["avg"] or 0

    # Optional: round rating (like 4.2 → 4.2)
    avg_rating = round(avg_rating, 1)

    return render(request, "admin/feedbacks.html", {
        "feedbacks": feedbacks,
        "total_feedbacks": total_feedbacks,
        "replied_count": replied_count,
        "pending_reply_count": pending_reply_count,
        "avg_rating": avg_rating
    })


def reply_feedback(request, id):

    feedback = get_object_or_404(Feedback, id=id)

    if request.method == "POST":

        reply = request.POST.get("reply")

        feedback.reply = reply
        feedback.save()

        messages.success(request, "Reply sent")
        return redirect("admin_feedbacks")

    return render(request, "admin/reply_feedback.html", {
        "feedback": feedback
    })

def add_category(request):

    if request.method == "POST":

        name = request.POST.get("name")

        ProductCategory.objects.create(name=name)

        messages.success(request, "Category added")
        return redirect("category_list")

    return render(request, "admin/add_category.html")

def category_list(request):

    categories = ProductCategory.objects.all()

    return render(request, "admin/category_list.html", {
        "categories": categories
    })
    
def edit_category(request, id):

    category = get_object_or_404(ProductCategory, id=id)

    if request.method == "POST":

        category.name = request.POST.get("name")
        category.save()

        messages.success(request, "Category updated")
        return redirect("category_list")

    return render(request, "admin/edit_category.html", {
        "category": category
    })

def delete_category(request, id):

    category = get_object_or_404(ProductCategory, id=id)
    category.delete()

    messages.success(request, "Category deleted")
    return redirect("category_list")

def add_product(request):

    categories = ProductCategory.objects.all()

    if request.method == "POST":

        product = Product.objects.create(
            name=request.POST.get("name"),
            category_id=request.POST.get("category"),
            price=request.POST.get("price"),
            quantity=request.POST.get("quantity"),
            description=request.POST.get("description"),
            delivery_date=request.POST.get("delivery_date") or None
        )

        images = request.FILES.getlist("images")

        for img in images:
            ProductImage.objects.create(product=product, image=img)

        messages.success(request, "Product added successfully")
        return redirect("product_list")

    return render(request, "admin/add_product.html", {"categories": categories})


def product_list(request):

    products = Product.objects.all()
    categories = ProductCategory.objects.all()

    search = request.GET.get("search")
    category = request.GET.get("category")

    if search:
        products = products.filter(name__icontains=search)

    if category:
        products = products.filter(category_id=category)

    return render(request, "admin/product_list.html", {
        "products": products,
        "categories": categories
    })


def edit_product(request, id):

    product = get_object_or_404(Product, id=id)
    categories = ProductCategory.objects.all()

    if request.method == "POST":

        product.name = request.POST.get("name")
        product.category_id = request.POST.get("category")
        product.price = request.POST.get("price")
        product.quantity = request.POST.get("quantity")
        product.description = request.POST.get("description")
        product.delivery_date = request.POST.get("delivery_date") or None
        product.save()

        # ADD NEW IMAGES
        images = request.FILES.getlist("images")

        for img in images:
            ProductImage.objects.create(product=product, image=img)

        messages.success(request, "Product updated")
        return redirect("product_list")

    return render(request, "admin/edit_product.html", {
        "product": product,
        "categories": categories
    })


def delete_product(request, id):

    product = get_object_or_404(Product, id=id)
    product.delete()

    messages.success(request, "Product deleted")
    return redirect("product_list")

def delete_product_image(request, id):

    image = get_object_or_404(ProductImage, id=id)
    image.delete()

    messages.success(request, "Image deleted")
    return redirect("product_list")

from .models import OutOfStockNotification
def product_notifications(request):

    notifications = OutOfStockNotification.objects.select_related("product").order_by("-created_at")

    return render(request, "admin/product_notifications.html", {
        "notifications": notifications
    })

from django.shortcuts import render, redirect
from .models import OutOfStockNotification

def admin_notifications(request):
    """
    Admin view to see all stock notifications with counts
    """

    user_id = request.session.get("admin_id")
    if not user_id:
        return redirect("login")

    # All notifications
    notifications = OutOfStockNotification.objects.select_related('product').filter(is_read=False).order_by('-created_at')
    # or use this
    # notifications = OutOfStockNotification.objects.all().select_related('product').all() to get all notifications
    # ✅ Counts
    out_of_stock_count = notifications.filter(notification_type='out_of_stock').count()
    low_stock_count = notifications.filter(notification_type='low_stock').count()
    unread_count = notifications.filter(is_read=False).count()

    context = {
        'notifications': notifications,
        'out_of_stock_count': out_of_stock_count,
        'low_stock_count': low_stock_count,
        'unread_count': unread_count,
    }

    return render(request, 'admin/notifications.html', context)

def mark_notification_read(request, notification_id):
    """
    Mark a notification as read
    """
    notification = get_object_or_404(OutOfStockNotification, id=notification_id)
    notification.is_read = True
    notification.save()
    
    messages.success(request, 'Notification marked as read')
    return redirect('admin_notifications')


def mark_all_notifications_read(request):
    """
    Mark all notifications as read
    """
    OutOfStockNotification.objects.all().update(is_read=True)
    messages.success(request, 'All notifications marked as read')
    return redirect('admin_notifications')


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db import transaction
from .models import Order, OrderItem, Product, OutOfStockNotification


def admin_orders(request):
    """Admin view to see all orders with status management"""
    user_id = request.session.get("admin_id")
    if not user_id:
        return redirect("login")

    status_filter = request.GET.get('status', '')
    payment_filter = request.GET.get('payment', '')
    payment_status_filter = request.GET.get('payment_status', '')
    search_query = request.GET.get('search', '')

    orders = Order.objects.all().select_related('user').prefetch_related('items')

    if status_filter:
        orders = orders.filter(order_status=status_filter)
    if payment_filter:
        orders = orders.filter(payment_method=payment_filter)
    if payment_status_filter:
        orders = orders.filter(payment_status=payment_status_filter)
    if search_query:
        from django.db import models as django_models
        orders = orders.filter(
            django_models.Q(order_number__icontains=search_query) |
            django_models.Q(user__name__icontains=search_query) |
            django_models.Q(full_name__icontains=search_query) |
            django_models.Q(phone__icontains=search_query)
        )

    total_orders = Order.objects.count()
    pending_orders = Order.objects.filter(order_status='pending').count()
    processing_orders = Order.objects.filter(order_status='processing').count()
    shipped_orders = Order.objects.filter(order_status='shipped').count()
    delivered_orders = Order.objects.filter(order_status='delivered').count()
    cancelled_orders = Order.objects.filter(order_status='cancelled').count()
    paid_orders = Order.objects.filter(payment_status='completed').count()
    pending_payment_orders = Order.objects.filter(payment_status='pending').count()

    context = {
        'orders': orders.order_by('-created_at'),
        'total_orders': total_orders,
        'pending_orders': pending_orders,
        'processing_orders': processing_orders,
        'shipped_orders': shipped_orders,
        'delivered_orders': delivered_orders,
        'cancelled_orders': cancelled_orders,
        'paid_orders': paid_orders,
        'pending_payment_orders': pending_payment_orders,
        'status_filter': status_filter,
        'payment_filter': payment_filter,
        'payment_status_filter': payment_status_filter,
        'search_query': search_query,
        'title': 'Manage Orders'
    }

    return render(request, 'admin/orders.html', context)


def admin_order_detail(request, order_id):
    """Admin view to see detailed order information"""
    user_id = request.session.get("admin_id")
    if not user_id:
        return redirect("login")

    order = get_object_or_404(Order, id=order_id)
    order_items = order.items.all().select_related('product')

    status_progress = {
        'pending': 0,
        'processing': 25,
        'confirmed': 50,
        'shipped': 75,
        'delivered': 100,
        'cancelled': 0,
    }

    context = {
        'order': order,
        'order_items': order_items,
        'progress_percentage': status_progress.get(order.order_status, 0),
        'title': f'Order #{order.order_number}'
    }

    return render(request, 'admin/order_detail.html', context)


def admin_update_order_status(request, order_id):
    """
    Update order status.
    - Cancelling restores product stock.
    - Delivering a COD order auto-sets payment_status = 'completed'.
    - Admin can also manually update payment_status via the detail form.
    """
    user_id = request.session.get("admin_id")
    if not user_id:
        return redirect("login")

    order = get_object_or_404(Order, id=order_id)

    if request.method == 'POST':
        new_status = request.POST.get('status')
        new_payment_status = request.POST.get('payment_status')   # optional manual override
        from_detail = request.POST.get('from_detail', False)

        valid_statuses = dict(Order.STATUS_CHOICES).keys()

        if new_status in valid_statuses:
            old_status = order.order_status
            order.order_status = new_status

            # --- Cancellation: restore stock ---
            if new_status == 'cancelled' and old_status != 'cancelled':
                with transaction.atomic():
                    for item in order.items.all():
                        product = item.product
                        product.quantity += item.quantity
                        product.save()

                        OutOfStockNotification.objects.create(
                            product=product,
                            notification_type='restocked',
                            message=(
                                f"✓ {product.name} has been restocked "
                                f"({item.quantity} units) due to order cancellation."
                            ),
                            is_read=False
                        )

                    # Reset COD payment to pending on cancellation
                    if order.payment_method == 'cash':
                        order.payment_status = 'pending'

                    order.save()
                messages.success(
                    request,
                    f'Order #{order.order_number} cancelled and stock restored!'
                )

            # --- Delivered + COD: auto-complete payment ---
            elif new_status == 'delivered' and order.payment_method == 'cash':
                order.payment_status = 'completed'
                order.save()
                messages.success(
                    request,
                    f'Order #{order.order_number} marked as Delivered. '
                    f'COD payment automatically set to Completed.'
                )

            # --- All other status changes ---
            else:
                order.save()
                messages.success(
                    request,
                    f'Order #{order.order_number} status updated to '
                    f'{dict(Order.STATUS_CHOICES)[new_status]}.'
                )

        # --- Manual payment status override (from order detail form) ---
        if new_payment_status in dict(Order.PAYMENT_STATUS_CHOICES).keys():
            order.payment_status = new_payment_status
            order.save()
            messages.success(
                request,
                f'Payment status for Order #{order.order_number} updated to '
                f'{dict(Order.PAYMENT_STATUS_CHOICES)[new_payment_status]}.'
            )

        if from_detail:
            return redirect('admin_order_detail', order_id=order.id)

    return redirect('admin_orders')


def admin_bulk_update_orders(request):
    """Bulk update order statuses"""
    user_id = request.session.get("admin_id")
    if not user_id:
        return redirect("login")

    if request.method == 'POST':
        order_ids = request.POST.getlist('order_ids')
        new_status = request.POST.get('status')

        if order_ids and new_status:
            count = Order.objects.filter(id__in=order_ids).update(order_status=new_status)
            messages.success(request, f'{count} order(s) updated to {new_status} successfully!')

    return redirect('admin_orders')









#User Module


from .models import Notification

def user_index(request):
    return render(request,'user/user_index.html')

def user_about(request):
    return render(request, 'user/user_about.html')
from .models import AdoptionRequest, Wishlist, Order

def user_profile(request):

    user_id = request.session.get('user_id')

    if not user_id:
        return redirect('login')

    user = tbl_User.objects.get(id=user_id)

    # ✅ Correct counts
    adoption_count = AdoptionRequest.objects.filter(
        user_id=user_id,
        status="Approved"
    ).count()

    order_count = Order.objects.filter(
        user_id=user_id
    ).count()

    wishlist_count = Wishlist.objects.filter(
        user_id=user_id
    ).count()

    return render(request, 'user/user_profile.html', {
        'user': user,
        'adoption_count': adoption_count,
        'order_count': order_count,
        'wishlist_count': wishlist_count,
    })

def edit_profile(request):

    user_id = request.session.get('user_id')

    if not user_id:
        return redirect('login')

    user = tbl_User.objects.get(id=user_id)

    if request.method == "POST":

        user.name = request.POST['name']
        user.email = request.POST['email']
        user.phone = request.POST['phone']
        user.address = request.POST['address']

        if request.FILES.get('photo'):
            user.profile_photo = request.FILES['photo']

        user.save()

        messages.success(request, "Profile updated successfully")

        return redirect('user_profile')

    return render(request, "user/edit_profile.html", {"user": user})


def change_password(request):

    user_id = request.session.get('user_id')

    if not user_id:
        return redirect('login')

    user = tbl_User.objects.get(id=user_id)

    if request.method == "POST":

        old_password = request.POST['old_password']
        new_password = request.POST['new_password']
        confirm_password = request.POST['confirm_password']

        if user.password != old_password:
            messages.error(request, "Old password incorrect")

        elif new_password != confirm_password:
            messages.error(request, "Passwords do not match")

        else:
            user.password = new_password
            user.save()
            messages.success(request, "Password changed successfully")
            return redirect('user_profile')

    return render(request, "user/change_password.html")
    
from django.shortcuts import render, get_object_or_404
from .models import Pet, PetCategory

def pet_search(request):

    pets = Pet.objects.all()
    categories = PetCategory.objects.all()

    category = request.GET.get('category')
    breed = request.GET.get('breed')
    min_age = request.GET.get('min_age')
    max_age = request.GET.get('max_age')

    if category:
        pets = pets.filter(category_id=category)

    if breed:
        pets = pets.filter(breed__icontains=breed)

    if min_age:
        pets = pets.filter(age__gte=min_age)

    if max_age:
        pets = pets.filter(age__lte=max_age)

    context = {
        "pets": pets,
        "categories": categories
    }

    return render(request, "user/search_pets.html", context)

def pet_detail(request, id):

    pet = get_object_or_404(Pet, id=id)

    user_id = request.session.get("user_id")

    is_favorite = False

    if user_id:
        is_favorite = Wishlist.objects.filter(
            user_id=user_id,
            pet=pet
        ).exists()

    return render(request,"user/pet_detail.html",{
        "pet":pet,
        "is_favorite":is_favorite
    })

from .models import AdoptionRequest
def adopt_pet(request, pet_id):

    user_id = request.session.get("user_id")

    if not user_id:
        return redirect("login")

    user = tbl_User.objects.get(id=user_id)
    pet = Pet.objects.get(id=pet_id)

    if request.method == "POST":

        name = request.POST.get("name")
        phone = request.POST.get("phone")
        address = request.POST.get("address")
        message = request.POST.get("message")

        AdoptionRequest.objects.create(
            user=user,
            pet=pet,
            name=name,
            phone=phone,
            address=address,
            message=message
        )

        messages.success(request,"Adoption request sent successfully")
        return redirect("search_pets")

    return render(request,"user/adopt_pet.html",{
        "user":user,
        "pet":pet
    })


def my_adoption_requests(request):

    user_id = request.session.get("user_id")

    if not user_id:
        return redirect("login")

    requests = AdoptionRequest.objects.filter(user_id=user_id).order_by("-request_date")

    # ✅ Correct counts
    total_requests = requests.count()
    approved_count = requests.filter(status="Approved").count()
    pending_count = requests.filter(status="Pending").count()
    rejected_count = requests.filter(status="Rejected").count()

    return render(request, "user/my_adoptions.html", {
        "requests": requests,
        "total_requests": total_requests,
        "approved_count": approved_count,
        "pending_count": pending_count,
        "rejected_count": rejected_count
    })

def cancel_adoption(request,id):

    adoption = get_object_or_404(AdoptionRequest,id=id)

    if adoption.status == "Pending":
        adoption.delete()
        messages.success(request,"Adoption request cancelled")

    return redirect("my_adoptions")

def adoption_history(request):

    user_id = request.session.get("user_id")

    if not user_id:
        return redirect("login")

    history = AdoptionRequest.objects.filter(
        user_id=user_id
    ).exclude(status="Pending").order_by("-request_date")

    # ✅ Correct counts
    total = history.count()
    approved = history.filter(status="Approved").count()
    rejected = history.filter(status="Rejected").count()

    return render(request, "user/adoption_history.html", {
        "history": history,
        "total": total,
        "approved": approved,
        "rejected": rejected
    })
from .models import Wishlist

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Wishlist, tbl_User, Pet, PetImage

# Add to wishlist
def pet_add_to_wishlist(request, pet_id):
    user_id = request.session.get("user_id")
    
    if not user_id:
        messages.warning(request, 'Please login to add to wishlist!')
        return redirect("login")
    
    try:
        user = tbl_User.objects.get(id=user_id)
        pet = get_object_or_404(Pet, id=pet_id)
        
        # Check if pet is already in wishlist
        wishlist_item, created = Wishlist.objects.get_or_create(user=user, pet=pet)
        
        if created:
            messages.success(request, f'{pet.name} added to your wishlist! ❤️')
        else:
            messages.info(request, f'{pet.name} is already in your wishlist!')
    
    except Pet.DoesNotExist:
        messages.error(request, 'Pet not found!')
    except tbl_User.DoesNotExist:
        messages.error(request, 'User not found!')
    
    return redirect('pet_detail', id=pet_id)


# Remove from wishlist
def pet_remove_from_wishlist(request, pet_id):
    user_id = request.session.get("user_id")
    
    if not user_id:
        messages.warning(request, 'Please login to manage wishlist!')
        return redirect("login")
    
    try:
        # Get the pet to show its name in message
        pet = get_object_or_404(Pet, id=pet_id)
        
        # Delete from wishlist
        deleted_count, _ = Wishlist.objects.filter(user_id=user_id, pet_id=pet_id).delete()
        
        if deleted_count > 0:
            messages.success(request, f'{pet.name} removed from your wishlist!')
        else:
            messages.warning(request, 'Pet not found in your wishlist!')
    
    except Pet.DoesNotExist:
        messages.error(request, 'Pet not found!')
    
    return redirect('pet_detail', id=pet_id)


# View wishlist
def pet_my_wishlist(request):
    user_id = request.session.get("user_id")
    
    if not user_id:
        messages.warning(request, 'Please login to view your wishlist!')
        return redirect("login")
    
    # Get user's wishlist with related data
    wishlist_items = Wishlist.objects.filter(user_id=user_id).select_related('pet', 'pet__category').prefetch_related('pet__images').order_by('-created_at')
    
    context = {
        'wishlist': wishlist_items,
        'title': 'My Wishlist'
    }
    
    return render(request, 'user/pet_wishlist.html', context)

def user_notifications(request):
    user_id = request.session.get("user_id")

    if user_id is None:
        return redirect("login")

    # notifications = Notification.objects.filter(user_id=user_id).order_by('-created_at')
    # or use this
    notifications = Notification.objects.all().select_related('user').filter(is_read=False).order_by('-created_at') # to get only unread notifications
    # ✅ correct counts
    total_notifications = notifications.count()
    unread_count = notifications.filter(is_read=False).count()
    read_count = notifications.filter(is_read=True).count()

    return render(request, "user/notifications.html", {
        "notifications": notifications,
        "total_notifications": total_notifications,
        "unread_count": unread_count,
        "read_count": read_count,
    })

from django.shortcuts import redirect, get_object_or_404
from .models import Notification

# ✅ Mark ALL as read
def mark_all_user_notifications_read(request):
    user_id = request.session.get("user_id")

    if not user_id:
        return redirect("login")

    Notification.objects.filter(user_id=user_id, is_read=False).update(is_read=True)

    return redirect("notifications")


# ✅ Mark ONE as read
def mark_single_user_notification_read(request, notification_id):
    user_id = request.session.get("user_id")

    if not user_id:
        return redirect("login")

    notification = get_object_or_404(Notification, id=notification_id, user_id=user_id)

    notification.is_read = True
    notification.save()

    return redirect("notifications")


def add_feedback(request):

    user_id = request.session.get("user_id")

    if not user_id:
        return redirect("login")

    user = tbl_User.objects.get(id=user_id)

    if request.method == "POST":

        message = request.POST.get("message")
        rating = request.POST.get("rating")

        Feedback.objects.create(
            user=user,
            message=message,
            rating=rating
        )

        messages.success(request, "Feedback submitted successfully")
        return redirect("my_feedbacks")

    return render(request, "user/add_feedback.html")

from django.db.models import Avg

def my_feedbacks(request):

    user_id = request.session.get("user_id")

    if not user_id:
        return redirect("login")

    feedbacks = Feedback.objects.filter(user_id=user_id).order_by("-created_at")

    # ✅ Calculate values
    total_feedbacks = feedbacks.count()
    replied_count = feedbacks.exclude(reply__isnull=True).exclude(reply__exact="").count()
    pending_count = total_feedbacks - replied_count
    avg_rating = feedbacks.aggregate(avg=Avg('rating'))['avg'] or 0

    return render(request, "user/my_feedbacks.html", {
        "feedbacks": feedbacks,
        "total_feedbacks": total_feedbacks,
        "replied_count": replied_count,
        "pending_count": pending_count,
        "avg_rating": round(avg_rating, 1),
    })
from django.db.models import Avg

def public_feedbacks(request):

    feedbacks = Feedback.objects.select_related("user").order_by("-created_at")

    total_reviews = feedbacks.count()
    avg_rating = feedbacks.aggregate(avg=Avg('rating'))['avg'] or 0

    return render(request, "user/public_feedbacks.html", {
        "feedbacks": feedbacks,
        "total_reviews": total_reviews,
        "avg_rating": round(avg_rating, 1),
    })
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Product, ProductWishlist, tbl_User

def user_product_list(request):
    """
    View function to display all products with their images and wishlist status
    """
    # Get all products with their related images
    products = Product.objects.all().prefetch_related('images').order_by('-created_at')
    
    # Get user's wishlist items if user is logged in via session
    user_id = request.session.get("user_id")
    wishlisted_product_ids = []
    
    if user_id:
        wishlisted_product_ids = ProductWishlist.objects.filter(
            user_id=user_id
        ).values_list('product_id', flat=True)
    
    context = {
        'products': products,
        'wishlisted_product_ids': list(wishlisted_product_ids),
        'title': 'All Products'
    }
    
    return render(request, 'user/products.html', context)


def product_add_to_wishlist(request, product_id):
    """
    Add a product to user's wishlist
    """
    # Check if user is logged in
    user_id = request.session.get("user_id")
    if not user_id:
        messages.warning(request, 'Please login to add items to wishlist!')
        return redirect("login")
    
    # Get user and product
    user = get_object_or_404(tbl_User, id=user_id)
    product = get_object_or_404(Product, id=product_id)
    
    # Check if product is already in wishlist
    wishlist_item, created = ProductWishlist.objects.get_or_create(
        user=user,
        product=product
    )
    
    if created:
        messages.success(request, f'{product.name} added to your wishlist!')
    else:
        messages.info(request, f'{product.name} is already in your wishlist!')
    
    # Redirect back to the page user came from
    return redirect(request.META.get('HTTP_REFERER', 'product_list'))


def product_remove_from_wishlist(request, product_id):
    """
    Remove a product from user's wishlist
    """
    # Check if user is logged in
    user_id = request.session.get("user_id")
    if not user_id:
        messages.warning(request, 'Please login to manage wishlist!')
        return redirect("login")
    
    product = get_object_or_404(Product, id=product_id)
    
    # Try to delete the wishlist item
    deleted_count, _ = ProductWishlist.objects.filter(
        user_id=user_id,
        product=product
    ).delete()
    
    if deleted_count > 0:
        messages.success(request, f'{product.name} removed from your wishlist!')
    else:
        messages.error(request, 'Product not found in your wishlist!')
    
    # Redirect back to the page user came from
    return redirect(request.META.get('HTTP_REFERER', 'product_list'))


def wishlist_view(request):
    """
    Display user's wishlist
    """
    # Check if user is logged in
    user_id = request.session.get("user_id")
    if not user_id:
        messages.warning(request, 'Please login to view your wishlist!')
        return redirect("login")
    
    # Get user's wishlist items
    wishlist_items = ProductWishlist.objects.filter(
        user_id=user_id
    ).select_related('product').prefetch_related('product__images').order_by('-created_at')
    
    context = {
        'wishlist': wishlist_items,
        'title': 'My Wishlist'
    }
    
    return render(request, 'user/my_wishlist.html', context)



from .models import Product, ProductWishlist, Cart, tbl_User

def add_to_cart(request, product_id):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect(f"/login/?next={request.path}")

    product = get_object_or_404(Product, id=product_id)

    # Check stock
    if product.quantity < 1:
        messages.error(request, f"'{product.name}' is out of stock.")
        return redirect('user_product_list')

    cart_item, created = Cart.objects.get_or_create(
        user_id=user_id,
        product=product,
        defaults={'quantity': 1}
    )

    if not created:
        # Already in cart — increment if stock allows
        if cart_item.quantity < product.quantity:
            cart_item.quantity += 1
            cart_item.save()
            messages.success(request, f"Quantity updated for '{product.name}'.")
        else:
            messages.warning(request, f"Cannot add more — only {product.quantity} in stock.")
    else:
        messages.success(request, f"'{product.name}' added to cart.")

    return redirect('user_product_list')


def update_cart(request, cart_item_id):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect('login')

    cart_item = get_object_or_404(Cart, id=cart_item_id, user_id=user_id)
    action = request.POST.get('action')

    if action == 'increase':
        if cart_item.quantity < cart_item.product.quantity:
            cart_item.quantity += 1
            cart_item.save()
        else:
            messages.warning(request, "Maximum available stock reached.")
    elif action == 'decrease':
        if cart_item.quantity > 1:
            cart_item.quantity -= 1
            cart_item.save()
        else:
            cart_item.delete()
            messages.info(request, "Item removed from cart.")
    
    return redirect('view_cart')


def remove_from_cart(request, cart_item_id):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect('login')

    cart_item = get_object_or_404(Cart, id=cart_item_id, user_id=user_id)
    product_name = cart_item.product.name
    cart_item.delete()
    messages.success(request, f"'{product_name}' removed from cart.")
    return redirect('view_cart')


def view_cart(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect(f"/login/?next=/cart/")

    cart_items = Cart.objects.filter(user_id=user_id).select_related('product').prefetch_related('product__images')
    
    grand_total = sum(item.subtotal() for item in cart_items)

    context = {
        'cart_items': cart_items,
        'grand_total': grand_total,
    }
    return render(request, 'user/cart.html', context)

import random
import time
from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db import transaction
from .models import Cart, Order, OrderItem, Product, tbl_User, OutOfStockNotification

def checkout(request):
    """
    Checkout page - collect delivery details and payment method
    """
    # Check if user is logged in
    user_id = request.session.get("user_id")
    if not user_id:
        messages.warning(request, 'Please login to checkout!')
        return redirect("login")
    
    # Get user and cart items
    user = get_object_or_404(tbl_User, id=user_id)
    cart_items = Cart.objects.filter(user=user).select_related('product')
    
    if not cart_items.exists():
        messages.warning(request, 'Your cart is empty!')
        return redirect('user_product_list')
    
    # Check stock availability
    stock_issues = []
    for item in cart_items:
        if item.quantity > item.product.quantity:
            stock_issues.append(f"{item.product.name} (Available: {item.product.quantity}, Requested: {item.quantity})")
    
    if stock_issues:
        messages.error(request, f'Sorry, the following items are out of stock or have insufficient quantity:\n{", ".join(stock_issues)}')
        return redirect('view_cart')
    
    # Calculate total - Use Decimal for calculations
    grand_total = sum(item.subtotal() for item in cart_items)
    tax = grand_total * Decimal('0.05')
    shipping = Decimal('50') if grand_total < Decimal('500') else Decimal('0')
    total = grand_total + tax + shipping
    
    if request.method == 'POST':
        # Get form data
        payment_method = request.POST.get('payment_method')
        full_name = request.POST.get('full_name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        city = request.POST.get('city')
        state = request.POST.get('state')
        pincode = request.POST.get('pincode')
        
        # Validate required fields
        if not all([full_name, email, phone, address, city, state, pincode, payment_method]):
            messages.error(request, 'Please fill all required fields!')
            return render(request, 'user/checkout.html', {
                'cart_items': cart_items,
                'grand_total': grand_total,
                'tax': tax,
                'shipping': shipping,
                'total': total,
                'user': user
            })
        
        # For card and UPI, we need additional validation
        if payment_method == 'card':
            card_number = request.POST.get('card_number')
            expiry = request.POST.get('expiry')
            cvv = request.POST.get('cvv')
            card_name = request.POST.get('card_name')
            
            if not all([card_number, expiry, cvv, card_name]):
                messages.error(request, 'Please fill all card details!')
                return render(request, 'user/checkout.html', {
                    'cart_items': cart_items,
                    'grand_total': grand_total,
                    'tax': tax,
                    'shipping': shipping,
                    'total': total,
                    'user': user,
                    'payment_method': payment_method
                })
            
            # Simple card validation (for demo)
            if len(card_number.replace(' ', '')) != 16:
                messages.error(request, 'Please enter a valid 16-digit card number!')
                return render(request, 'user/checkout.html', {
                    'cart_items': cart_items,
                    'grand_total': grand_total,
                    'tax': tax,
                    'shipping': shipping,
                    'total': total,
                    'user': user,
                    'payment_method': payment_method
                })
            
            # Generate transaction ID
            transaction_id = f"CARD{int(time.time())}{random.randint(100, 999)}"
            
        elif payment_method == 'upi':
            upi_id = request.POST.get('upi_id')
            
            if not upi_id:
                messages.error(request, 'Please enter UPI ID!')
                return render(request, 'user/checkout.html', {
                    'cart_items': cart_items,
                    'grand_total': grand_total,
                    'tax': tax,
                    'shipping': shipping,
                    'total': total,
                    'user': user,
                    'payment_method': payment_method
                })
            
            # Basic UPI validation
            if '@' not in upi_id:
                messages.error(request, 'Please enter a valid UPI ID (e.g., name@bank)!')
                return render(request, 'user/checkout.html', {
                    'cart_items': cart_items,
                    'grand_total': grand_total,
                    'tax': tax,
                    'shipping': shipping,
                    'total': total,
                    'user': user,
                    'payment_method': payment_method
                })
            
            transaction_id = f"UPI{int(time.time())}{random.randint(100, 999)}"
            
        else:  # cash on delivery
            transaction_id = None
        
        # Create order with transaction to ensure data integrity
        low_stock_notifications = []
        out_of_stock_notifications = []
        
        with transaction.atomic():
            # Create order
            order = Order.objects.create(
                user=user,
                total_amount=total,
                payment_method=payment_method,
                full_name=full_name,
                email=email,
                phone=phone,
                address=address,
                city=city,
                state=state,
                pincode=pincode,
                transaction_id=transaction_id,
                payment_status='completed' if payment_method != 'cash' else 'pending',
                order_status='confirmed' if payment_method != 'cash' else 'pending'
            )
            
            # Create order items and update product stock
            for cart_item in cart_items:
                # Create order item
                OrderItem.objects.create(
                    order=order,
                    product=cart_item.product,
                    quantity=cart_item.quantity,
                    price=cart_item.product.price
                )
                
                # Reduce product stock using the model method
                product = cart_item.product
                notification_message = product.reduce_stock(cart_item.quantity)
                
                # Create notification if needed
                if notification_message:
                    notification_type = 'out_of_stock' if product.quantity == 0 else 'low_stock'
                    
                    OutOfStockNotification.objects.create(
                        product=product,
                        notification_type=notification_type,
                        message=notification_message,
                        is_read=False
                    )
                    
                    if notification_type == 'out_of_stock':
                        out_of_stock_notifications.append(notification_message)
                    else:
                        low_stock_notifications.append(notification_message)
            
            # Clear cart
            cart_items.delete()
        
        # Show notifications for low/out of stock items
        if low_stock_notifications:
            for notification in low_stock_notifications:
                messages.warning(request, notification)
        
        if out_of_stock_notifications:
            for notification in out_of_stock_notifications:
                messages.error(request, notification)
        
        # Success message
        messages.success(request, f'Order placed successfully! Order ID: {order.order_number}')
        return redirect('order_confirmation', order_id=order.id)
    
    context = {
        'cart_items': cart_items,
        'grand_total': grand_total,
        'tax': tax,
        'shipping': shipping,
        'total': total,
        'user': user,
        'title': 'Checkout'
    }
    
    return render(request, 'user/checkout.html', context)


def order_confirmation(request, order_id):
    """
    Show order confirmation page
    """
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("login")
    
    order = get_object_or_404(Order, id=order_id, user_id=user_id)
    order_items = order.items.all().select_related('product')
    
    context = {
        'order': order,
        'order_items': order_items,
        'title': 'Order Confirmation'
    }
    
    return render(request, 'user/order_confirmation.html', context)


def my_orders(request):
    """
    Display all orders for the user
    """
    user_id = request.session.get("user_id")
    if not user_id:
        messages.warning(request, 'Please login to view orders!')
        return redirect("login")
    
    orders = Order.objects.filter(user_id=user_id).prefetch_related('items__product')
    
    context = {
        'orders': orders,
        'title': 'My Orders'
    }
    
    return render(request, 'user/my_orders.html', context)


def order_detail(request, order_id):
    """
    Display detailed order information
    """
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("login")
    
    order = get_object_or_404(Order, id=order_id, user_id=user_id)
    order_items = order.items.all().select_related('product')
    
    context = {
        'order': order,
        'order_items': order_items,
        'title': f'Order #{order.order_number}'
    }
    
    return render(request, 'user/order_detail.html', context)

def cancel_order(request, order_id):
    """
    Cancel an order
    """
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("login")
    
    order = get_object_or_404(Order, id=order_id, user_id=user_id)
    order.order_status = 'cancelled'
    order.save()
    messages.success(request, 'Order cancelled successfully!')
    return redirect('my_orders')


import random
import time
from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db import transaction
from .models import Cart, Order, OrderItem, Product, tbl_User, OutOfStockNotification

def buy_now(request, product_id):
    """
    Direct purchase of a single product (Buy Now)
    """
    # Check if user is logged in
    user_id = request.session.get("user_id")
    if not user_id:
        messages.warning(request, 'Please login to purchase!')
        return redirect("login")
    
    # Get product
    product = get_object_or_404(Product, id=product_id)
    user = get_object_or_404(tbl_User, id=user_id)
    
    # Check if product is in stock
    if product.quantity <= 0:
        messages.error(request, f'Sorry, {product.name} is out of stock!')
        return redirect('user_product_list')
    
    # Get quantity from POST or default to 1
    quantity = int(request.POST.get('quantity', 1)) if request.method == 'POST' else 1
    
    # Validate quantity
    if quantity > product.quantity:
        messages.error(request, f'Only {product.quantity} items available in stock!')
        return redirect('user_product_list')
    
    if quantity <= 0:
        messages.error(request, 'Invalid quantity!')
        return redirect('user_product_list')
    
    # Calculate totals
    subtotal = product.price * quantity
    tax = subtotal * Decimal('0.05')
    shipping = Decimal('50') if subtotal < Decimal('500') else Decimal('0')
    total = subtotal + tax + shipping
    
    if request.method == 'POST':
        # Get form data
        payment_method = request.POST.get('payment_method')
        full_name = request.POST.get('full_name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        city = request.POST.get('city')
        state = request.POST.get('state')
        pincode = request.POST.get('pincode')
        
        # Validate required fields
        if not all([full_name, email, phone, address, city, state, pincode, payment_method]):
            messages.error(request, 'Please fill all required fields!')
            return render(request, 'user/buy_now.html', {
                'product': product,
                'quantity': quantity,
                'subtotal': subtotal,
                'tax': tax,
                'shipping': shipping,
                'total': total,
                'user': user,
                'title': 'Buy Now'
            })
        
        # Payment method validation
        if payment_method == 'card':
            card_number = request.POST.get('card_number')
            expiry = request.POST.get('expiry')
            cvv = request.POST.get('cvv')
            card_name = request.POST.get('card_name')
            
            if not all([card_number, expiry, cvv, card_name]):
                messages.error(request, 'Please fill all card details!')
                return render(request, 'user/buy_now.html', {
                    'product': product,
                    'quantity': quantity,
                    'subtotal': subtotal,
                    'tax': tax,
                    'shipping': shipping,
                    'total': total,
                    'user': user,
                    'payment_method': payment_method,
                    'title': 'Buy Now'
                })
            
            if len(card_number.replace(' ', '')) != 16:
                messages.error(request, 'Please enter a valid 16-digit card number!')
                return render(request, 'user/buy_now.html', {
                    'product': product,
                    'quantity': quantity,
                    'subtotal': subtotal,
                    'tax': tax,
                    'shipping': shipping,
                    'total': total,
                    'user': user,
                    'payment_method': payment_method,
                    'title': 'Buy Now'
                })
            
            transaction_id = f"CARD{int(time.time())}{random.randint(100, 999)}"
            
        elif payment_method == 'upi':
            upi_id = request.POST.get('upi_id')
            
            if not upi_id:
                messages.error(request, 'Please enter UPI ID!')
                return render(request, 'user/buy_now.html', {
                    'product': product,
                    'quantity': quantity,
                    'subtotal': subtotal,
                    'tax': tax,
                    'shipping': shipping,
                    'total': total,
                    'user': user,
                    'payment_method': payment_method,
                    'title': 'Buy Now'
                })
            
            if '@' not in upi_id:
                messages.error(request, 'Please enter a valid UPI ID (e.g., name@bank)!')
                return render(request, 'user/buy_now.html', {
                    'product': product,
                    'quantity': quantity,
                    'subtotal': subtotal,
                    'tax': tax,
                    'shipping': shipping,
                    'total': total,
                    'user': user,
                    'payment_method': payment_method,
                    'title': 'Buy Now'
                })
            
            transaction_id = f"UPI{int(time.time())}{random.randint(100, 999)}"
            
        else:  # cash on delivery
            transaction_id = None
        
        # Create order with transaction
        low_stock_notifications = []
        out_of_stock_notifications = []
        
        with transaction.atomic():
            # Create order
            order = Order.objects.create(
                user=user,
                total_amount=total,
                payment_method=payment_method,
                full_name=full_name,
                email=email,
                phone=phone,
                address=address,
                city=city,
                state=state,
                pincode=pincode,
                transaction_id=transaction_id,
                payment_status='completed' if payment_method != 'cash' else 'pending',
                order_status='confirmed' if payment_method != 'cash' else 'pending'
            )
            
            # Create order item
            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=quantity,
                price=product.price
            )
            
            # Reduce product stock
            notification_message = product.reduce_stock(quantity)
            
            # Create notification if needed
            if notification_message:
                notification_type = 'out_of_stock' if product.quantity == 0 else 'low_stock'
                
                OutOfStockNotification.objects.create(
                    product=product,
                    notification_type=notification_type,
                    message=notification_message,
                    is_read=False
                )
                
                if notification_type == 'out_of_stock':
                    out_of_stock_notifications.append(notification_message)
                else:
                    low_stock_notifications.append(notification_message)
        
        # Show notifications
        if low_stock_notifications:
            for notification in low_stock_notifications:
                messages.warning(request, notification)
        
        if out_of_stock_notifications:
            for notification in out_of_stock_notifications:
                messages.error(request, notification)
        
        # Success message
        messages.success(request, f'Order placed successfully! Order ID: {order.order_number}')
        return redirect('order_confirmation', order_id=order.id)
    
    # GET request - show buy now form
    context = {
        'product': product,
        'quantity': quantity,
        'subtotal': subtotal,
        'tax': tax,
        'shipping': shipping,
        'total': total,
        'user': user,
        'title': 'Buy Now'
    }
    
    return render(request, 'user/buy_now.html', context)


def update_buy_now_quantity(request, product_id):
    """
    Update quantity for buy now (AJAX or form submit)
    """
    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        return redirect('buy_now', product_id=product_id, quantity=quantity)
    return redirect('buy_now', product_id=product_id)

# def product_wishlist(request):
#     user_id = request.session.get("user_id")

#     if not user_id:
#         return redirect("login")

#     user = tbl_User.objects.get(id=user_id)

#     wishlist_items = ProductWishlist.objects.filter(user=user)

#     context = {
#         "wishlist_items": wishlist_items,
#         "user": user,
#         "title": "My Wishlist"
#     }

#     return render(request, "user/my_wishlist.html", context)