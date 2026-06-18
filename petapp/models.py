from django.db import models
from django.utils.timezone import now

# Create your models here.
class tbl_User(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    password = models.CharField(max_length=100)
    address = models.TextField()
    profile_photo = models.ImageField(upload_to="user_photos/", blank=True, null=True)
    status = models.CharField(max_length=15, default="not_blocked")

    created_at = models.DateTimeField(auto_now_add=True)   # ✅ CHANGE THIS

    def __str__(self):
        return self.name

class Admin(models.Model):
    email = models.EmailField()
    password = models.CharField(max_length=100)


from django.db import models

class PetCategory(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True) 

    def __str__(self):
        return self.name 
    
class Pet(models.Model):

    name = models.CharField(max_length=100)
    category = models.ForeignKey(PetCategory, on_delete=models.CASCADE)

    age = models.PositiveIntegerField()
    breed = models.CharField(max_length=100)

    food = models.CharField(max_length=200, blank=True)   # NEW
    vaccination = models.CharField(max_length=200, blank=True)  # NEW
    vaccinated = models.BooleanField(default=False)
    vaccination_date = models.DateField(null=True, blank=True)

    description = models.TextField()

    is_adopted = models.BooleanField(default=False)

    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True) 

    def __str__(self):
        return self.name


class PetImage(models.Model):
    pet = models.ForeignKey(Pet, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to='pet_images/')


class AdoptionRequest(models.Model):

    user = models.ForeignKey(tbl_User, on_delete=models.CASCADE)
    pet = models.ForeignKey(Pet, on_delete=models.CASCADE)

    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    address = models.TextField()

    message = models.TextField(blank=True)

    status = models.CharField(
        max_length=20,
        default="Pending",
        choices=[
            ("Pending","Pending"),
            ("Approved","Approved"),
            ("Rejected","Rejected")
        ]
    )
    reject_reason = models.TextField(blank=True, null=True)  # ⭐ NEW
    request_date = models.DateTimeField(auto_now_add=True) 

class Wishlist(models.Model):

    user = models.ForeignKey(tbl_User, on_delete=models.CASCADE)
    pet = models.ForeignKey(Pet, on_delete=models.CASCADE)

    created_at = models.DateTimeField(default=now) 

    class Meta:
        unique_together = ("user", "pet")


class Notification(models.Model):

    user = models.ForeignKey(tbl_User, on_delete=models.CASCADE)

    message = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True) 

    is_read = models.BooleanField(default=False)

    def __str__(self):
        return self.message



class Feedback(models.Model):

    user = models.ForeignKey(tbl_User, on_delete=models.CASCADE)

    message = models.TextField()

    rating = models.IntegerField()  # 1 to 5

    reply = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True) 

    def __str__(self):
        return f"{self.user.name} - {self.rating}⭐"



class ProductCategory(models.Model):
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True) 

    def __str__(self):
        return self.name


from django.db import models
from datetime import datetime

class Product(models.Model):
    name = models.CharField(max_length=150)
    category = models.ForeignKey('ProductCategory', on_delete=models.CASCADE)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField()
    description = models.TextField()
    delivery_date = models.DateField(null=True, blank=True)  # NEW FIELD
    created_at = models.DateTimeField(auto_now_add=True) 
    
    def __str__(self):
        return self.name
    
    def check_and_notify_low_stock(self):
        """Check if product is low on stock and return notification message"""
        if self.quantity == 0:
            return f"⚠️ {self.name} is now OUT OF STOCK!"
        elif self.quantity <= 5:
            return f"⚠️ {self.name} is running low! Only {self.quantity} left in stock."
        return None
    
    def reduce_stock(self, quantity):
        """Reduce product stock and return notification if needed"""
        if self.quantity >= quantity:
            self.quantity -= quantity
            self.save()
            return self.check_and_notify_low_stock()
        return None


class OutOfStockNotification(models.Model):
    """Model to track out-of-stock notifications"""
    NOTIFICATION_TYPES = [
        ('low_stock', 'Low Stock'),
        ('out_of_stock', 'Out of Stock'),
        ('restocked', 'Restocked'),
    ]
    
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='notifications')
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True) 
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.product.name} - {self.get_notification_type_display()}"


class ProductImage(models.Model):

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="images")

    image = models.ImageField(upload_to="product_images/")



class ProductWishlist(models.Model):

    user = models.ForeignKey(tbl_User, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)

    created_at = models.DateTimeField(auto_now_add=True) 

    class Meta:
        unique_together = ('user', 'product')  # prevent duplicate

    def __str__(self):
        return f"{self.user.name} - {self.product.name}"

class Cart(models.Model):
    user = models.ForeignKey(tbl_User, on_delete=models.CASCADE, related_name='cart_items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='cart_items')
    quantity = models.PositiveIntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True) 

    class Meta:
        unique_together = ('user', 'product')

    def __str__(self):
        return f"{self.user.name} - {self.product.name} x {self.quantity}"

    def subtotal(self):
        return self.product.price * self.quantity

class Order(models.Model):
    PAYMENT_CHOICES = [
        ('card', 'Credit/Debit Card'),
        ('upi', 'UPI'),
        ('cash', 'Cash on Delivery'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('confirmed', 'Confirmed'),
        ('shipped', 'Shipped'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]

    # FIX: Added PAYMENT_STATUS_CHOICES so get_payment_status_display() works
    # and admin_update_order_status can validate the value.
    PAYMENT_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    ]

    user = models.ForeignKey(tbl_User, on_delete=models.CASCADE, related_name='orders')
    order_number = models.CharField(max_length=50, unique=True)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_CHOICES)

    # FIX: Added choices= so get_payment_status_display() returns a human label
    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS_CHOICES,
        default='pending'
    )

    order_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')

    # Billing details
    full_name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    address = models.TextField()
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    pincode = models.CharField(max_length=10)

    transaction_id = models.CharField(max_length=100, blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    # FIX: auto_now=True so updated_at actually updates on every save
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Order #{self.order_number} - {self.user.name}"

    def save(self, *args, **kwargs):
        if not self.order_number:
            import random
            import time
            timestamp = int(time.time())
            random_num = random.randint(100, 999)
            self.order_number = f"ORD{timestamp}{random_num}"
        super().save(*args, **kwargs)


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.product.name} x {self.quantity}"

    def save(self, *args, **kwargs):
        self.subtotal = self.price * self.quantity
        super().save(*args, **kwargs)