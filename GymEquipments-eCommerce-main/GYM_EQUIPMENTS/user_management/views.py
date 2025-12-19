from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.hashers import make_password
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.views.decorators.http import require_POST
from django.contrib import messages
from .models import Register, Category, Product, Order, Feedback
from .forms import ProductForm
from django.contrib import messages

from .models import Register, Category, Product, CartItem, Order, Feedback
from .forms import CategoryForm, FeedbackForm


# 🏠 Home Page
def HOME(request):
    products = Product.objects.all()
    context = {
        'products': products,
        'is_admin': request.user.is_authenticated and (request.user.is_staff or request.user.is_superuser),
        'total_users': Register.objects.count() if hasattr(request.user, 'is_staff') and request.user.is_staff else 0,
        'total_products': Product.objects.count(),
        'total_orders': Order.objects.count() if hasattr(request.user, 'is_staff') and request.user.is_staff else 0,
    }
    return render(request, 'home.html', context)

# ℹ️ About Page
def about(request):
    return render(request, 'about.html')


# 🔐 Login
def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
        
    error = None
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            # Set the usertype in the session
            request.session['usertype'] = user.usertype 
            return redirect('home')
        else:
            error = "Invalid username or password"
    return render(request, 'login.html', {'error': error})

# 🧾 Register
def REGISTER(request):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']
        phone = request.POST['phone']
        image = request.FILES.get('image')
        
        # The create_user method automatically handles password hashing.
        Register.objects.create_user(
            username=username,
            email=email,
            password=password,
            phone=phone,
            image=image,
            usertype='user'
        )
        return redirect('login')
    return render(request, 'register.html')


# 🧍‍♂️ Logout
def do_logout(request):
    logout(request)
    return redirect('home')


# 🧱 Add Category
def create_category(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('view_category')
    else:
        form = CategoryForm()
    return render(request, 'createcategory.html', {'form': form})


# 📦 View Category
def view_category(request):
    categories = Category.objects.all()
    return render(request, 'viewcategory.html', {'categories': categories})


# Helper: admin check used by decorators (must be defined before use)
def is_admin(user):
    return user.is_authenticated and (user.is_staff or user.is_superuser)


# Edit Category
@login_required
@user_passes_test(is_admin)
def edit_category(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    if request.method == 'POST':
        form = CategoryForm(request.POST, request.FILES, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category updated successfully!')
            return redirect('view_category')
    else:
        form = CategoryForm(instance=category)
    return render(request, 'createcategory.html', {'form': form, 'title': 'Edit Category', 'category': category})


# Delete Category
@login_required
@user_passes_test(is_admin)
def delete_category(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    if request.method == 'POST':
        try:
            category.delete()
            messages.success(request, 'Category deleted successfully!')
        except Exception as e:
            messages.error(request, f'Error deleting category: {str(e)}')
    return redirect('view_category')


# 🔍 Product Detail
def product_detail(request, id):
    product = get_object_or_404(Product, id=id)
    return render(request, 'product_detail.html', {
        'product': product
    })


# 🛒 Add to Cart
@login_required
def add_to_cart(request, id):
    product = get_object_or_404(Product, id=id)

    if request.method == 'POST':
        try:
            quantity = int(request.POST.get('quantity', 1))
        except (TypeError, ValueError):
            quantity = 1

        if quantity < 1:
            messages.error(request, "Quantity must be at least 1.")
            return redirect('product_detail', id=id)

        if quantity > product.stock:
            messages.error(request, "Requested quantity exceeds available stock.")
            return redirect('product_detail', id=id)

        cart_item, created = CartItem.objects.get_or_create(user=request.user, product=product)
        if not created:
            # ensure we don't exceed stock when incrementing
            new_qty = cart_item.quantity + quantity
            if new_qty > product.stock:
                messages.error(request, "Requested quantity exceeds available stock.")
                return redirect('product_detail', id=id)
            cart_item.quantity = new_qty
        else:
            cart_item.quantity = quantity
        cart_item.save()
        messages.success(request, f"{product.name} added to your cart!")
        return redirect('cart')

    # fallback: redirect to product detail
    return redirect('product_detail', id=id)


# 🧾 View Cart
@login_required(login_url='/login/')
def cart(request):
    items = CartItem.objects.filter(user=request.user)
    total = sum(item.product.price * item.quantity for item in items)
    return render(request, 'cart.html', {'items': items, 'total': total})


# 💳 Buy Now Confirmation
@login_required(login_url='/login/')
def buy_now_confirm(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    return render(request, 'buy_now_confirm.html', {'product': product})

# Process Buy Now
@login_required
def process_buy_now(request, product_id):
    if request.method == 'POST':
        product = get_object_or_404(Product, id=product_id)
        # Create the order
        order = Order.objects.create(
            user=request.user,
            product=product,
            quantity=1
        )
        # Remove from cart if exists
        CartItem.objects.filter(user=request.user, product=product).delete()
        # Calculate total
        total = product.price * order.quantity
        
        # Render the checkout template with order details
        return render(request, 'checkout.html', {
            'order': order,
            'product': product,
            'total': total
        })
    return redirect('product_detail', product_id=product_id)

# 💳 Buy Now (Direct Checkout) - Kept for backward compatibility
@login_required(login_url='/login/')
def buy_now(request, product_id):
    return redirect('buy_now_confirm', product_id=product_id)


# ✏️ Update Quantity
@login_required(login_url='/login/')
def update_cart_item(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, user=request.user)
    quantity = int(request.POST.get('quantity', 1))
    if quantity > 0:
        item.quantity = quantity
        item.save()
    else:
        item.delete()
    return redirect('cart')


# ❌ Remove from Cart
@login_required(login_url='/login/')
def remove_cart_item(request, item_id):
    CartItem.objects.filter(id=item_id, user=request.user).delete()
    return redirect('cart')


# 🛍️ Checkout Cart
@login_required(login_url='/login/')
def checkout_cart(request):
    cart_items = CartItem.objects.filter(user=request.user)
    if not cart_items.exists():
        messages.warning(request, "Your cart is empty!")
        return redirect('cart')
    
    # Create orders for each cart item
    for item in cart_items:
        Order.objects.create(
            user=request.user,
            product=item.product,
            quantity=item.quantity
        )
    
    # Clear the cart
    cart_items.delete()
    
    # Get the list of products for the success page
    products = [item.product for item in cart_items]
    total = sum(item.product.price * item.quantity for item in cart_items)
    
    return render(request, 'checkout.html', {
        'products': products,
        'total': total,
        'item_count': len(products)
    })

# ========== PRODUCT MANAGEMENT ==========


@login_required
@user_passes_test(is_admin)
def manage_products(request):
    products = Product.objects.all()
    return render(request, 'manage_products.html', {
        'products': products
    })

@login_required
@user_passes_test(is_admin)
def add_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            # Automatically set is_available based on stock
            product.is_available = product.stock > 0
            product.save()
            messages.success(request, 'Product added successfully!')
            return redirect('manage_products')
    else:
        form = ProductForm()
    
    return render(request, 'add_product.html', {'form': form})

@login_required
@user_passes_test(is_admin)
def edit_product(request, id):
    product = get_object_or_404(Product, id=id)
    
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            product = form.save(commit=False)
            # Update is_available based on stock
            product.is_available = product.stock > 0
            product.save()
            messages.success(request, 'Product updated successfully!')
            return redirect('manage_products')
    else:
        form = ProductForm(instance=product)
    
    return render(request, 'add_product.html', {
        'form': form,
        'title': 'Edit Product',
        'product': product
    })

@login_required
@user_passes_test(is_admin)
def delete_product(request, id):
    product = get_object_or_404(Product, id=id)
    if request.method == "POST":
        try:
            product.delete()
            messages.success(request, 'Product deleted successfully!')
        except Exception as e:
            messages.error(request, f'Error deleting product: {str(e)}')
    return redirect('manage_products')

# ========== ADMIN FEATURES ==========

# Manage Users
@login_required
def manage_users(request):
    if not (request.user.is_staff or request.user.is_superuser):
        return redirect('home')
    users = Register.objects.all()
    return render(request, 'manageusers.html', {'users': users})

# View Orders
@login_required
def view_orders(request):
    if request.user.is_staff or request.user.is_superuser:
        orders = Order.objects.all().order_by('-ordered_at')
    else:
        orders = Order.objects.filter(user=request.user).order_by('-ordered_at')
    return render(request, 'orders.html', {'orders': orders})


# View Feedback (Admin)
@login_required
def view_feedback(request):
    if not (request.user.is_staff or request.user.is_superuser):
        return redirect('home')
    feedback = Feedback.objects.all().order_by('-created_at')
    return render(request, 'viewfeedback.html', {'feedback': feedback})

# Respond to Feedback
@login_required
def respond_feedback(request, feedback_id):
    if not (request.user.is_staff or request.user.is_superuser):
        return redirect('home')
    
    feedback = get_object_or_404(Feedback, id=feedback_id)
    
    if request.method == 'POST':
        response_text = request.POST.get('response', '').strip()
        if response_text:
            feedback.response = response_text
            feedback.save()
            messages.success(request, 'Response submitted successfully!')
        else:
            messages.error(request, 'Response cannot be empty.')
        
        return redirect('view_feedback')
    
    return redirect('view_feedback')

# USER FEATURE

# User Profile
@login_required
def profile(request):
    return render(request, 'profile.html', {'user': request.user})

# Submit Feedback
@login_required
def submit_feedback(request):
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            feedback = form.save(commit=False)
            feedback.user = request.user
            feedback.save()
            messages.success(request, "Thank you for your feedback!")
            return redirect('home')
    else:
        form = FeedbackForm()
    return render(request, 'submitfeedback.html', {'form': form})