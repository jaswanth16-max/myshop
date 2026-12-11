from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.views.decorators.http import require_POST
from django.utils.http import url_has_allowed_host_and_scheme
from django.db import transaction
from django.db.models import Avg, Count
from .models import Product, Order, OrderItem, Address, WishlistItem, Review
from .forms import RegisterForm, CheckoutForm


# HOME
def home(request):

    featured_products = Product.objects.filter(
        is_featured=True
    )[:8]

    latest_products = Product.objects.order_by(
        "-created_at"
    )[:8]

    categories = (
        Product.objects
        .values_list("category", flat=True)
        .distinct()
    )

    return render(
        request,
        "home.html",
        {
            "featured_products": featured_products,
            "latest_products": latest_products,
            "categories": categories,
        }
    )


# PRODUCTS
def products(request):

    products = Product.objects.all()

    search = request.GET.get("q", "")
    category = request.GET.get("category", "")
    sort = request.GET.get("sort", "")

    if search:
        from django.db.models import Q
        products = products.filter(
            Q(name__icontains=search)
            | Q(description__icontains=search)
            | Q(brand__icontains=search)
            | Q(category__icontains=search)
        )

    if category:
        products = products.filter(
            category=category
        )

    if sort == "low":
        products = products.order_by("price")

    elif sort == "high":
        products = products.order_by("-price")

    elif sort == "new":
        products = products.order_by("-created_at")

    categories = (
        Product.objects
        .values_list("category", flat=True)
        .distinct()
    )

    paginator = Paginator(products, 12)

    page_number = request.GET.get("page")

    page_obj = paginator.get_page(page_number)

    return render(
        request,
        "products.html",
        {
            "products": page_obj,
            "categories": categories,
            "search": search,
            "selected_category": category,
            "selected_sort": sort,
        }
    )


# PRODUCT DETAILS
def product_detail(request, pk):

    product = get_object_or_404(
        Product,
        pk=pk
    )

    related_products = Product.objects.filter(
        category=product.category
    ).exclude(pk=product.pk)[:4]

    reviews = Review.objects.filter(product=product).select_related("user")
    review_summary = reviews.aggregate(average=Avg("rating"), count=Count("id"))
    can_review = False
    if request.user.is_authenticated:
        can_review = OrderItem.objects.filter(
            order__user=request.user,
            order__status__in=["Confirmed", "Shipped", "Delivered"],
            product=product,
        ).exists()

    return render(
        request,
        "product_detail.html",
        {
            "product": product,
            "related_products": related_products,
            "reviews": reviews,
            "review_average": review_summary["average"] or 0,
            "review_count": review_summary["count"] or 0,
            "can_review": can_review,
            "user_review": reviews.filter(user=request.user).first()
                if request.user.is_authenticated else None,
        }
    )


# CART
def cart(request):

    cart_data = request.session.get(
        "cart",
        {}
    )

    cart_items = []

    total = 0

    for product_id, quantity in cart_data.items():

        product = get_object_or_404(
            Product,
            id=product_id
        )

        subtotal = product.sale_price * quantity

        cart_items.append(
            {
                "product": product,
                "quantity": quantity,
                "subtotal": subtotal,
            }
        )

        total += subtotal

    shipping = 0 if total >= 1000 or total == 0 else 50

    grand_total = total + shipping

    return render(
        request,
        "cart.html",
        {
            "cart_items": cart_items,
            "total": total,
            "shipping": shipping,
            "grand_total": grand_total,
        }
    )


# ADD TO CART
@require_POST
def add_to_cart(request, pk):

    product = get_object_or_404(
        Product,
        pk=pk
    )

    cart_data = request.session.get(
        "cart",
        {}
    )

    product_id = str(product.id)

    current_quantity = cart_data.get(
        product_id,
        0
    )

    if current_quantity >= product.stock:

        messages.error(
            request,
            "Sorry, this product is out of stock."
        )

        return redirect("cart")

    cart_data[product_id] = current_quantity + 1

    request.session["cart"] = cart_data

    messages.success(
        request,
        f"{product.name} added to your cart."
    )

    return redirect("cart")


# UPDATE CART
@require_POST
def update_cart(request, pk):

    if request.method == "POST":

        cart_data = request.session.get(
            "cart",
            {}
        )

        product = get_object_or_404(
            Product,
            pk=pk
        )

        try:
            quantity = int(
                request.POST.get(
                    "quantity",
                    1
                )
            )
        except ValueError:
            quantity = 1

        if quantity <= 0:

            cart_data.pop(
                str(pk),
                None
            )

        elif quantity > product.stock:

            messages.error(
                request,
                f"Only {product.stock} items are available."
            )

        else:

            cart_data[str(pk)] = quantity

        request.session["cart"] = cart_data

    return redirect("cart")


# REMOVE FROM CART
@require_POST
def remove_from_cart(request, pk):

    cart_data = request.session.get(
        "cart",
        {}
    )

    cart_data.pop(
        str(pk),
        None
    )

    request.session["cart"] = cart_data

    return redirect("cart")


# REGISTER
def register(request):

    if request.method == "POST":

        form = RegisterForm(
            request.POST
        )

        if form.is_valid():

            user = form.save()

            login(
                request,
                user
            )

            messages.success(
                request,
                "Account created successfully!"
            )

            return redirect("home")

    else:

        form = RegisterForm()

    return render(
        request,
        "register.html",
        {
            "form": form
        }
    )


# CHECKOUT
@login_required
def checkout(request):
    cart_data = request.session.get("cart", {})
    if not cart_data:
        messages.info(request, "Your cart is empty.")
        return redirect("cart")

    cart_items = []
    total = 0

    # Re-read current product prices and stock on every checkout request.
    for product_id, raw_quantity in list(cart_data.items()):
        try:
            quantity = int(raw_quantity)
        except (TypeError, ValueError):
            cart_data.pop(str(product_id), None)
            continue

        product = Product.objects.filter(pk=product_id).first()
        if product is None or quantity < 1:
            cart_data.pop(str(product_id), None)
            continue
        if quantity > product.stock:
            messages.error(request, f"Only {product.stock} of {product.name} are currently available.")
            return redirect("cart")

        subtotal = product.sale_price * quantity
        cart_items.append({"product": product, "quantity": quantity, "subtotal": subtotal})
        total += subtotal

    request.session["cart"] = cart_data
    if not cart_items:
        messages.info(request, "Your cart is empty.")
        return redirect("cart")

    shipping = 0 if total >= 1000 else 50
    grand_total = total + shipping

    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            try:
                # Atomic order creation prevents partial orders if stock changes
                # while the customer is checking out.
                with transaction.atomic():
                    locked_items = []
                    fresh_total = 0
                    for item in cart_items:
                        product = Product.objects.select_for_update().get(pk=item["product"].pk)
                        quantity = item["quantity"]
                        if product.stock < quantity:
                            raise ValueError(
                                f"Only {product.stock} of {product.name} are currently available."
                            )
                        line_total = product.sale_price * quantity
                        locked_items.append((product, quantity, product.sale_price))
                        fresh_total += line_total

                    fresh_shipping = 0 if fresh_total >= 1000 else 50
                    order = form.save(commit=False)
                    order.user = request.user
                    order.total = fresh_total + fresh_shipping
                    order.save()

                    for product, quantity, unit_price in locked_items:
                        OrderItem.objects.create(
                            order=order,
                            product=product,
                            quantity=quantity,
                            price=unit_price,
                        )
                        product.stock -= quantity
                        product.save(update_fields=["stock"])

            except ValueError as exc:
                messages.error(request, str(exc))
                return redirect("cart")

            request.session["cart"] = {}
            messages.success(request, f"Order #{order.pk} placed successfully.")
            return redirect("orders")
    else:
        initial = {}
        if request.user.is_authenticated:
            initial = {
                "email": request.user.email,
                "full_name": request.user.get_full_name(),
            }
        form = CheckoutForm(initial=initial)

    return render(
        request,
        "checkout.html",
        {
            "form": form,
            "cart_items": cart_items,
            "total": total,
            "shipping": shipping,
            "grand_total": grand_total,
        },
    )


# ORDERS
@login_required
def orders(request):

    orders = Order.objects.filter(
        user=request.user
    ).prefetch_related(
        "items"
    ).order_by(
        "-created_at"
    )

    return render(
        request,
        "orders.html",
        {
            "orders": orders
        }
    )

@login_required
def account(request):
    addresses = Address.objects.filter(user=request.user)
    recent_orders = Order.objects.filter(
        user=request.user
    ).order_by("-created_at")[:5]

    return render(request, "account.html", {
        "addresses": addresses,
        "recent_orders": recent_orders,
    })


@login_required
def wishlist(request):
    items = WishlistItem.objects.filter(
        user=request.user
    ).select_related("product")

    return render(request, "wishlist.html", {
        "wishlist_items": items,
    })


@login_required
@require_POST
def wishlist_toggle(request, pk):
    product = get_object_or_404(Product, pk=pk)

    item, created = WishlistItem.objects.get_or_create(
        user=request.user,
        product=product,
    )

    if not created:
        item.delete()
        messages.info(request, "Product removed from wishlist.")
    else:
        messages.success(request, "Product added to wishlist.")

    next_url = request.POST.get("next", "")
    if next_url and url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return redirect(next_url)
    return redirect("wishlist")


@login_required
@require_POST
def add_review(request, pk):
    product = get_object_or_404(Product, pk=pk)

    try:
        rating = int(request.POST.get("rating", "5"))
    except (TypeError, ValueError):
        rating = 0

    comment = request.POST.get("comment", "").strip()

    if not 1 <= rating <= 5:
        messages.error(request, "Choose a rating between 1 and 5.")
        return redirect("product_detail", pk=pk)

    if len(comment) > 1000:
        messages.error(request, "Your review must be 1000 characters or fewer.")
        return redirect("product_detail", pk=pk)

    # Only customers who purchased this product can review it.
    purchased = OrderItem.objects.filter(
        order__user=request.user,
        order__status__in=["Confirmed", "Shipped", "Delivered"],
        product=product,
    ).exists()

    if not purchased:
        messages.error(
            request,
            "You can review this product after purchasing it.",
        )
        return redirect("product_detail", pk=pk)

    review, created = Review.objects.update_or_create(
        user=request.user,
        product=product,
        defaults={"rating": rating, "comment": comment},
    )

    messages.success(
        request,
        "Review saved successfully." if created else "Review updated successfully.",
    )
    return redirect("product_detail", pk=pk)
