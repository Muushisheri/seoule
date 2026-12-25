import logging
from decimal import Decimal, InvalidOperation
import cloudinary.uploader
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.hashers import make_password, check_password
from .models import Customer, Seller, Look, Product, Cart, Order

logger = logging.getLogger(__name__)


def _upload_image(file_obj, folder):
    if not file_obj:
        return ''
    result = cloudinary.uploader.upload(file_obj, folder=folder)
    return result.get('secure_url', '')


def _get_look_urls(look):
    c1 = look.color_1_url or (look.color_1_image.url if look.color_1_image else '')
    c2 = look.color_2_url or (look.color_2_image.url if look.color_2_image else '')
    c3 = look.color_3_url or (look.color_3_image.url if look.color_3_image else '')
    return c1, c2, c3


def _get_product_urls(product):
    p1 = product.image_url or (product.image.url if product.image else '')
    p2 = product.image_2_url or (product.image_2.url if product.image_2 else '')
    p3 = product.image_3_url or (product.image_3.url if product.image_3 else '')
    return p1, p2, p3


# ---------------- MAIN PAGES ----------------
def home(request):
    return render(request, 'home.html')


def shop(request):
    looks = list(Look.objects.all().prefetch_related('items').order_by('-id'))
    for look in looks:
        c1, c2, c3 = _get_look_urls(look)
        look.c1_src = c1
        look.c2_src = c2
        look.c3_src = c3
        for item in look.items.all():
            p1, p2, p3 = _get_product_urls(item)
            item.p1_src = p1
            item.p2_src = p2
            item.p3_src = p3
            item.default_src = p2 or p1 or p3
    return render(request, 'shop.html', {'looks': looks})


# ---------------- CUSTOMER ----------------
def register_customer(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')

        if Customer.objects.filter(email=email).exists():
            return render(request, 'register_customer.html', {'error': 'Email already registered.'})

        Customer.objects.create(name=name, email=email, password=make_password(password))
        return redirect('login_customer')

    return render(request, 'register_customer.html')


def login_customer(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')
        customer = Customer.objects.filter(email__iexact=email).first()

        if customer:
            valid = check_password(password, customer.password)
            if not valid and customer.password == password:
                customer.password = make_password(password)
                customer.save(update_fields=['password'])
                valid = True

            if valid:
                request.session['customer_id'] = customer.id
                request.session['customer_name'] = customer.name
                return redirect('products')

        return render(request, 'login_customer.html', {'error': 'Invalid email or password.'})

    return render(request, 'login_customer.html')


def logout_customer(request):
    request.session.pop('customer_id', None)
    request.session.pop('customer_name', None)
    return redirect('home')


def _resolve_color_variant(product, color_idx):
    look = product.look
    p1, p2, p3 = _get_product_urls(product)

    if color_idx == '0':
        img = p1 or p2 or p3
        col = (look.color_1_name if look else '') or 'Color 1'
    elif color_idx == '2':
        img = p3 or p2 or p1
        col = (look.color_3_name if look else '') or 'Color 3'
    else:
        img = p2 or p1 or p3
        col = (look.color_2_name if look else '') or 'Color 2'
    return img, col


def add_to_cart(request, product_id):
    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('login_customer')

    product = get_object_or_404(Product, id=product_id)
    if product.quantity < 1:
        return redirect('products')

    color_idx = request.GET.get('color', '1')
    selected_img, selected_col = _resolve_color_variant(product, color_idx)

    cart_item, created = Cart.objects.get_or_create(
        customer_id=customer_id,
        product=product,
        selected_color=selected_col,
        defaults={'selected_image': selected_img, 'qty': 1},
    )
    if not created:
        if selected_img and cart_item.selected_image != selected_img:
            cart_item.selected_image = selected_img
        if cart_item.qty < product.quantity:
            cart_item.qty += 1
        cart_item.save()

    return redirect('cart')


def add_full_look(request, look_id):
    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('login_customer')

    look = get_object_or_404(Look, id=look_id)
    color_idx = request.GET.get('color', '1')

    for product in look.items.all():
        if product.quantity > 0:
            selected_img, selected_col = _resolve_color_variant(product, color_idx)
            cart_item, created = Cart.objects.get_or_create(
                customer_id=customer_id,
                product=product,
                selected_color=selected_col,
                defaults={'selected_image': selected_img, 'qty': 1},
            )
            if not created:
                if selected_img and cart_item.selected_image != selected_img:
                    cart_item.selected_image = selected_img
                if cart_item.qty < product.quantity:
                    cart_item.qty += 1
                cart_item.save()

    return redirect('cart')


def cart_view(request):
    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('login_customer')

    items = Cart.objects.filter(customer_id=customer_id).select_related('product')
    total = Decimal('0.00')
    for item in items:
        item.subtotal = item.product.price * item.qty
        total += item.subtotal

    return render(request, 'cart.html', {'items': items, 'total': total})


def increase_cart(request, cart_id):
    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('login_customer')

    cart_item = get_object_or_404(Cart, id=cart_id, customer_id=customer_id)
    if cart_item.qty < cart_item.product.quantity:
        cart_item.qty += 1
        cart_item.save()
    return redirect('cart')


def decrease_cart(request, cart_id):
    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('login_customer')

    cart_item = get_object_or_404(Cart, id=cart_id, customer_id=customer_id)
    if cart_item.qty > 1:
        cart_item.qty -= 1
        cart_item.save()
    else:
        cart_item.delete()
    return redirect('cart')


def remove_from_cart(request, cart_id):
    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('login_customer')

    cart_item = get_object_or_404(Cart, id=cart_id, customer_id=customer_id)
    cart_item.delete()
    return redirect('cart')


def checkout_view(request):
    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('login_customer')

    items = Cart.objects.filter(customer_id=customer_id).select_related('product')
    total = Decimal('0.00')
    for item in items:
        item.subtotal = item.product.price * item.qty
        total += item.subtotal

    if request.method == 'POST':
        if not items.exists():
            return redirect('cart')

        full_name = request.POST.get('full_name', '').strip()
        phone = request.POST.get('phone', '').strip()
        address = request.POST.get('address', '').strip()
        full_address = f"{full_name}\n{address}\nPhone: {phone}"

        Order.objects.create(customer_id=customer_id, address=full_address, total=total)

        for item in items:
            if item.product.quantity >= item.qty:
                item.product.quantity -= item.qty
            else:
                item.product.quantity = 0
            item.product.save()

        items.delete()
        return redirect('my_orders')

    return render(request, 'checkout.html', {'items': items, 'total': total})


def my_orders(request):
    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('login_customer')

    orders = Order.objects.filter(customer_id=customer_id).order_by('-created_at')
    return render(request, 'orders.html', {'orders': orders})


# ---------------- SELLER ----------------
def register_seller(request):
    if request.method == 'POST':
        name = (request.POST.get('name') or request.POST.get('shop_name') or '').strip()
        email = request.POST.get('email', '').strip().lower()
        gst_number = request.POST.get('gst_number', '').strip().upper()
        password = request.POST.get('password', '')

        if not name or not email or not password:
            return render(request, 'register_seller.html', {'error': 'Name, email, and password are required.'})

        if Seller.objects.filter(email=email).exists():
            return render(request, 'register_seller.html', {'error': 'Email already registered.'})

        if gst_number and Seller.objects.filter(gst_number=gst_number).exists():
            return render(request, 'register_seller.html', {'error': 'GST number already registered.'})

        seller = Seller.objects.create(
            name=name,
            email=email,
            gst_number=gst_number or None,
            password=make_password(password),
        )
        request.session['seller_id'] = seller.id
        request.session['seller_name'] = seller.name
        return redirect('add_product')

    return render(request, 'register_seller.html')


def login_seller(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')
        seller = Seller.objects.filter(email__iexact=email).first()

        if seller:
            valid = check_password(password, seller.password)
            if not valid and seller.password == password:
                seller.password = make_password(password)
                seller.save(update_fields=['password'])
                valid = True

            if valid:
                request.session['seller_id'] = seller.id
                request.session['seller_name'] = seller.name
                return redirect('add_product')

        return render(request, 'login_seller.html', {'error': 'Invalid email or password.'})

    return render(request, 'login_seller.html')


def logout_seller(request):
    request.session.pop('seller_id', None)
    request.session.pop('seller_name', None)
    return redirect('home')


def seller_home(request):
    seller_id = request.session.get('seller_id')
    if not seller_id:
        return redirect('login_seller')

    products = Product.objects.filter(seller_id=seller_id)
    return render(request, 'seller_home.html', {'products': products})


def add_product(request):
    seller_id = request.session.get('seller_id')
    if not seller_id:
        return redirect('login_seller')

    if request.method == 'POST':
        try:
            c1_url = _upload_image(request.FILES.get('color_1_image'), 'seoule/looks')
            c2_url = _upload_image(request.FILES.get('color_2_image'), 'seoule/looks')
            c3_url = _upload_image(request.FILES.get('color_3_image'), 'seoule/looks')

            look = Look.objects.create(
                seller_id=seller_id,
                title=request.POST.get('look_title', '').strip(),
                color_1_name=request.POST.get('color_1_name', 'ROSE').strip().upper(),
                color_1_url=c1_url,
                color_2_name=request.POST.get('color_2_name', 'BEIGE').strip().upper(),
                color_2_url=c2_url,
                color_3_name=request.POST.get('color_3_name', 'NOIR').strip().upper(),
                color_3_url=c3_url,
            )

            pieces = [
                ('Top', 'top'),
                ('Bottom', 'bottom'),
                ('Accessories', 'accessories'),
                ('Footwear', 'footwear'),
                ('Jewellery', 'jewellery'),
            ]
            for category, prefix in pieces:
                name = request.POST.get(f'{prefix}_name', '').strip()
                price_raw = request.POST.get(f'{prefix}_price', '').strip()
                qty_raw = request.POST.get(f'{prefix}_qty', '').strip() or '1'

                if not name or not price_raw:
                    continue

                try:
                    price_val = Decimal(price_raw)
                    qty_val = max(0, int(qty_raw))
                except (InvalidOperation, ValueError):
                    continue

                p1_url = _upload_image(request.FILES.get(f'{prefix}_image'), 'seoule/products')
                p2_url = _upload_image(request.FILES.get(f'{prefix}_image_2'), 'seoule/products')
                p3_url = _upload_image(request.FILES.get(f'{prefix}_image_3'), 'seoule/products')

                Product.objects.create(
                    seller_id=seller_id,
                    look=look,
                    name=name,
                    category=category,
                    price=price_val,
                    quantity=qty_val,
                    image_url=p1_url,
                    image_2_url=p2_url,
                    image_3_url=p3_url,
                )

            return redirect('products')
        except Exception as exc:
            logger.exception("add_product failed: %s", exc)
            return render(
                request,
                'add_product.html',
                {'error': f'Upload failed: {exc}'},
                status=500,
            )

    return render(request, 'add_product.html')
