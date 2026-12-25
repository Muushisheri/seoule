from django.core.validators import RegexValidator
from django.db import models
from django.utils import timezone

gst_validator = RegexValidator(
    regex=r'^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$',
    message='Enter a valid 15-character GSTIN (e.g. 32AABCU9603R1ZM).'
)


class Customer(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=128)

    def __str__(self):
        return self.name


class Seller(models.Model):
    name = models.CharField(max_length=150, default='Store')
    email = models.EmailField(unique=True)
    gst_number = models.CharField(
        max_length=15,
        unique=True,
        validators=[gst_validator],
        blank=True,
        null=True,
    )
    password = models.CharField(max_length=255)  # Store hashed password via make_password()
    is_gst_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.name} ({self.email})"


class Look(models.Model):
    seller = models.ForeignKey(Seller, on_delete=models.CASCADE, related_name='looks')
    title = models.CharField(max_length=150)
    color_1_name = models.CharField(max_length=50, default='ROSE')
    color_1_image = models.ImageField(upload_to='looks/', blank=True, null=True)
    color_1_url = models.URLField(max_length=500, blank=True, default='')
    color_2_name = models.CharField(max_length=50, default='BEIGE')
    color_2_image = models.ImageField(upload_to='looks/', blank=True, null=True)
    color_2_url = models.URLField(max_length=500, blank=True, default='')
    color_3_name = models.CharField(max_length=50, default='NOIR')
    color_3_image = models.ImageField(upload_to='looks/', blank=True, null=True)
    color_3_url = models.URLField(max_length=500, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class Product(models.Model):
    PIECE_CHOICES = [
        ('Top', 'Top'),
        ('Bottom', 'Bottom'),
        ('Accessories', 'Accessories'),
        ('Footwear', 'Footwear'),
        ('Jewellery', 'Jewellery'),
    ]
    seller = models.ForeignKey(Seller, on_delete=models.CASCADE, related_name='products')
    look = models.ForeignKey(Look, on_delete=models.CASCADE, related_name='items', null=True, blank=True)
    name = models.CharField(max_length=150)
    category = models.CharField(max_length=60, choices=PIECE_CHOICES, default='Top')
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)
    image = models.ImageField(upload_to='products/', blank=True, null=True)
    image_url = models.URLField(max_length=500, blank=True, default='')
    image_2 = models.ImageField(upload_to='products/', blank=True, null=True)
    image_2_url = models.URLField(max_length=500, blank=True, default='')
    image_3 = models.ImageField(upload_to='products/', blank=True, null=True)
    image_3_url = models.URLField(max_length=500, blank=True, default='')
    description = models.TextField(blank=True, default='')

    def __str__(self):
        return f"{self.name} ({self.category})"


class Cart(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='cart_items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    qty = models.PositiveIntegerField(default=1)
    selected_color = models.CharField(max_length=50, blank=True, default='')
    selected_image = models.CharField(max_length=500, blank=True, default='')

    def __str__(self):
        return f"{self.customer.name} - {self.product.name} ({self.selected_color})"


class Order(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='orders')
    address = models.TextField()
    total = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order #{self.id} - {self.customer.name}"
