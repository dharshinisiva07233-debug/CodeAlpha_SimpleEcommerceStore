from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models

class Product(models.Model):
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=40)
    description = models.TextField()
    price = models.DecimalField(max_digits=9, decimal_places=2, validators=[MinValueValidator(0)])
    stock = models.PositiveIntegerField(default=10)
    emoji = models.CharField(max_length=8, default="🛍️")
    image_url = models.URLField(blank=True)
    wishers = models.ManyToManyField(settings.AUTH_USER_MODEL, blank=True, related_name="wishlist")
    def __str__(self):
        return self.name

class Review(models.Model):
    product = models.ForeignKey(Product, models.CASCADE, related_name="reviews")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, models.CASCADE)
    rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.CharField(max_length=300, blank=True)
    class Meta:
        unique_together = ("product", "user")

class Order(models.Model):
    STATUS = [(s, s) for s in ("Placed", "Shipped", "Delivered", "Cancelled")]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, models.CASCADE)
    name = models.CharField(max_length=80)
    phone = models.CharField(max_length=15)
    address = models.TextField(max_length=300)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=10, choices=STATUS, default="Placed")
    created = models.DateTimeField(auto_now_add=True)

class OrderItem(models.Model):
    order = models.ForeignKey(Order, models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, models.PROTECT)
    price = models.DecimalField(max_digits=9, decimal_places=2)
    quantity = models.PositiveIntegerField()
