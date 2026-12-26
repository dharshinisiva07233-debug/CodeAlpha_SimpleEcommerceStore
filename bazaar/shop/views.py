from decimal import Decimal
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db import transaction
from django.db.models import Avg, Q, F
from django.forms import ModelForm
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from .models import Product, Review, Order, OrderItem

COUPONS = {"WELCOME10": Decimal("0.10")}

class CheckoutForm(ModelForm):
    class Meta:
        model = Order
        fields = ["name", "phone", "address"]

def cart_count(request):
    return {"cart_count": sum(request.session.get("cart", {}).values())}

def landing(request):
    cats = Product.objects.values_list("category", flat=True).distinct().order_by("category")
    return render(request, "landing.html", {"cats": cats, "featured": Product.objects.order_by("-pk")[:4]})

def home(request):
    q, cat, sort = (request.GET.get(k, "") for k in ("q", "cat", "sort"))
    items = Product.objects.annotate(rating=Avg("reviews__rating"))
    if q:
        items = items.filter(Q(name__icontains=q) | Q(description__icontains=q))
    if cat:
        items = items.filter(category=cat)
    items = items.order_by({"low": "price", "high": "-price"}.get(sort, "name"))
    cats = Product.objects.values_list("category", flat=True).distinct().order_by("category")
    return render(request, "home.html", {"products": items, "cats": cats, "q": q, "cat": cat, "sort": sort})

def product(request, pk):
    p = get_object_or_404(Product, pk=pk)
    if request.method == "POST" and request.user.is_authenticated:
        rating = request.POST.get("rating")
        if rating in {"1", "2", "3", "4", "5"}:
            Review.objects.update_or_create(product=p, user=request.user, defaults={
                "rating": int(rating), "comment": request.POST.get("comment", "")[:300]})
            messages.success(request, "Review saved")
        return redirect("product", pk)
    return render(request, "product.html", {
        "p": p, "reviews": p.reviews.select_related("user"),
        "avg": p.reviews.aggregate(a=Avg("rating"))["a"],
        "related": Product.objects.filter(category=p.category).exclude(pk=pk)[:4]})

def cart_data(request):
    cart = request.session.get("cart", {})
    rows = [{"p": p, "qty": cart[str(p.pk)], "sum": p.price * cart[str(p.pk)]}
            for p in Product.objects.filter(pk__in=cart)]
    sub = sum((r["sum"] for r in rows), Decimal(0))
    code = request.session.get("coupon", "")
    off = (sub * COUPONS.get(code, 0)).quantize(Decimal("0.01"))
    ship = Decimal(0) if not sub or sub >= 999 else Decimal(49)
    return {"rows": rows, "sub": sub, "code": code, "off": off, "ship": ship, "total": sub - off + ship}

@require_POST
def cart_update(request, pk):
    p = get_object_or_404(Product, pk=pk)
    cart = request.session.get("cart", {})
    try:
        qty = int(request.POST.get("qty", ""))
    except ValueError:
        qty = cart.get(str(pk), 0) + 1
    qty = max(0, min(qty, p.stock))
    if qty:
        cart[str(pk)] = qty
        messages.success(request, f"{p.name}: {qty} in your cart")
    else:
        cart.pop(str(pk), None)
        messages.info(request, f"{p.name} is not in your cart" if p.stock else f"{p.name} is sold out")
    request.session["cart"] = cart
    return redirect("cart")

def cart(request):
    if request.method == "POST":
        code = request.POST.get("code", "").strip().upper()
        if code in COUPONS:
            request.session["coupon"] = code
            messages.success(request, "Coupon applied")
        else:
            messages.error(request, "That coupon code is not valid")
        return redirect("cart")
    return render(request, "cart.html", cart_data(request))

@login_required
def checkout(request):
    data = cart_data(request)
    if not data["rows"]:
        return redirect("cart")
    form = CheckoutForm(request.POST or None)
    if form.is_valid():
        with transaction.atomic():
            short = []
            for r in data["rows"]:
                # Reduce stock only if enough is left, so two buyers cannot oversell
                done = Product.objects.filter(pk=r["p"].pk, stock__gte=r["qty"]).update(stock=F("stock") - r["qty"])
                if not done:
                    short.append(r["p"].name)
            if short:
                transaction.set_rollback(True)
            else:
                order = form.save(commit=False)
                order.user, order.total = request.user, data["total"]
                order.save()
                for r in data["rows"]:
                    OrderItem.objects.create(order=order, product=r["p"], price=r["p"].price, quantity=r["qty"])
        if short:
            messages.error(request, "Not enough stock for: " + ", ".join(short))
            return redirect("cart")
        request.session.pop("cart", None)
        request.session.pop("coupon", None)
        messages.success(request, f"Order #{order.pk} placed. Pay cash on delivery.")
        return redirect("orders")
    return render(request, "checkout.html", {**data, "form": form})

@login_required
def orders(request):
    qs = Order.objects.filter(user=request.user).prefetch_related("items__product").order_by("-created")
    return render(request, "orders.html", {"orders": qs})

@login_required
@require_POST
def cancel(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)
    with transaction.atomic():
        if Order.objects.filter(pk=pk, status="Placed").update(status="Cancelled"):
            for i in order.items.all():
                Product.objects.filter(pk=i.product_id).update(stock=F("stock") + i.quantity)
            messages.success(request, f"Order #{pk} cancelled")
    return redirect("orders")

@login_required
def wishlist(request):
    return render(request, "home.html", {"products": request.user.wishlist.all(), "saved": True})

@login_required
@require_POST
def wish(request, pk):
    p = get_object_or_404(Product, pk=pk)
    if p.wishers.filter(pk=request.user.pk).exists():
        p.wishers.remove(request.user)
        messages.info(request, "Removed from wishlist")
    else:
        p.wishers.add(request.user)
        messages.success(request, "Saved to wishlist")
    return redirect("product", pk)

def register(request):
    form = UserCreationForm(request.POST or None)
    if form.is_valid():
        login(request, form.save())
        return redirect("home")
    return render(request, "registration/register.html", {"form": form})
