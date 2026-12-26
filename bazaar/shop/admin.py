from django.contrib import admin
from .models import Product, Review, Order, OrderItem

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price", "stock")
    list_editable = ("price", "stock")
    search_fields = ("name",)

class Items(admin.TabularInline):
    model = OrderItem
    extra = 0

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "total", "status", "created")
    list_filter = ("status",)
    inlines = [Items]

admin.site.register(Review)
