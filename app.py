import os
import json
from datetime import datetime
from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, session, make_response
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_migrate import Migrate
from werkzeug.utils import secure_filename
from werkzeug.exceptions import NotFound
import stripe
from models import db, User, Product, ProductImage, ProductVariant, Category, Order, OrderItem, WishlistItem, Newsletter, Address
from config import Config
import secrets
import string

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
migrate = Migrate(app, db)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

stripe.api_key = app.config.get('STRIPE_SECRET_KEY')

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def generate_order_number():
    timestamp = datetime.now().strftime('%Y%m%d')
    random_str = ''.join(secrets.choice(string.digits) for _ in range(6))
    return f'PTS{timestamp}{random_str}'

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def get_cart():
    if 'cart' not in session:
        session['cart'] = []
    return session['cart']

def get_cart_count():
    cart = get_cart()
    return sum(item['quantity'] for item in cart)

def get_cart_total():
    cart = get_cart()
    total = 0
    for item in cart:
        variant = ProductVariant.query.get(item['variant_id'])
        if variant:
            total += variant.get_price() * item['quantity']
    return total

@app.context_processor
def inject_globals():
    cart_count = get_cart_count()
    wishlist_count = 0
    if current_user.is_authenticated:
        wishlist_count = WishlistItem.query.filter_by(user_id=current_user.id).count()
    return dict(
        cart_count=cart_count,
        wishlist_count=wishlist_count,
        now=datetime.utcnow(),
        FREE_SHIPPING_THRESHOLD=app.config['FREE_SHIPPING_THRESHOLD']
    )

@app.after_request
def add_no_cache_headers(response):
    if app.config.get('CACHE_NO_STORE', False):
        response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '0'
    return response

@app.route('/')
def index():
    new_arrivals = Product.query.filter_by(is_published=True, is_new=True).order_by(Product.created_at.desc()).limit(12).all()
    mens_products = Product.query.filter_by(is_published=True, gender='mens').order_by(Product.created_at.desc()).limit(12).all()
    womens_products = Product.query.filter_by(is_published=True, gender='womens').order_by(Product.created_at.desc()).limit(12).all()
    
    return render_template('index.html', 
                         new_arrivals=new_arrivals,
                         mens_products=mens_products,
                         womens_products=womens_products)

@app.route('/shop')
@app.route('/shop/<gender>')
def shop(gender=None):
    page = request.args.get('page', 1, type=int)
    sort_by = request.args.get('sort', 'newest')
    category_slug = request.args.get('category')
    
    query = Product.query.filter_by(is_published=True)
    
    if gender in ['mens', 'womens']:
        query = query.filter_by(gender=gender)
    
    if category_slug:
        category = Category.query.filter_by(slug=category_slug).first()
        if category:
            query = query.filter_by(category_id=category.id)
    
    if sort_by == 'price_low':
        query = query.order_by(Product.base_price.asc())
    elif sort_by == 'price_high':
        query = query.order_by(Product.base_price.desc())
    else:
        query = query.order_by(Product.created_at.desc())
    
    products = query.paginate(page=page, per_page=24, error_out=False)
    categories = Category.query.filter_by(gender=gender).all() if gender else Category.query.all()
    
    return render_template('shop/collection.html', 
                         products=products, 
                         gender=gender,
                         categories=categories,
                         current_sort=sort_by)

@app.route('/product/<slug>')
def product_detail(slug):
    product = Product.query.filter_by(slug=slug, is_published=True).first_or_404()
    related_products = Product.query.filter(
        Product.category_id == product.category_id,
        Product.id != product.id,
        Product.is_published == True
    ).limit(4).all()
    
    return render_template('shop/product_detail.html', 
                         product=product,
                         related_products=related_products)

@app.route('/cart')
def cart():
    cart_items = []
    cart = get_cart()
    
    for item in cart:
        variant = ProductVariant.query.get(item['variant_id'])
        if variant:
            cart_items.append({
                'variant': variant,
                'product': variant.product,
                'quantity': item['quantity'],
                'subtotal': variant.get_price() * item['quantity']
            })
    
    subtotal = sum(item['subtotal'] for item in cart_items)
    shipping = 0 if subtotal >= app.config['FREE_SHIPPING_THRESHOLD'] else app.config['SHIPPING_COST']
    total = subtotal + shipping
    
    return render_template('shop/cart.html', 
                         cart_items=cart_items,
                         subtotal=subtotal,
                         shipping=shipping,
                         total=total)

@app.route('/api/cart/add', methods=['POST'])
def add_to_cart():
    data = request.get_json()
    variant_id = data.get('variant_id')
    quantity = data.get('quantity', 1)
    
    variant = ProductVariant.query.get(variant_id)
    if not variant or not variant.is_in_stock():
        return jsonify({'success': False, 'message': 'Product not available'}), 400
    
    cart = get_cart()
    
    for item in cart:
        if item['variant_id'] == variant_id:
            item['quantity'] += quantity
            break
    else:
        cart.append({'variant_id': variant_id, 'quantity': quantity})
    
    session['cart'] = cart
    session.modified = True
    
    return jsonify({
        'success': True,
        'cart_count': get_cart_count(),
        'message': 'Added to cart'
    })

@app.route('/api/cart/update', methods=['POST'])
def update_cart():
    data = request.get_json()
    variant_id = data.get('variant_id')
    quantity = data.get('quantity', 1)
    
    cart = get_cart()
    
    for item in cart:
        if item['variant_id'] == variant_id:
            if quantity <= 0:
                cart.remove(item)
            else:
                item['quantity'] = quantity
            break
    
    session['cart'] = cart
    session.modified = True
    
    return jsonify({
        'success': True,
        'cart_count': get_cart_count(),
        'cart_total': get_cart_total()
    })

@app.route('/api/cart/remove', methods=['POST'])
def remove_from_cart():
    data = request.get_json()
    variant_id = data.get('variant_id')
    
    cart = get_cart()
    cart = [item for item in cart if item['variant_id'] != variant_id]
    
    session['cart'] = cart
    session.modified = True
    
    return jsonify({
        'success': True,
        'cart_count': get_cart_count()
    })

@app.route('/checkout')
def checkout():
    cart = get_cart()
    if not cart:
        return redirect(url_for('cart'))
    
    cart_items = []
    for item in cart:
        variant = ProductVariant.query.get(item['variant_id'])
        if variant:
            cart_items.append({
                'variant': variant,
                'product': variant.product,
                'quantity': item['quantity'],
                'subtotal': variant.get_price() * item['quantity']
            })
    
    subtotal = sum(item['subtotal'] for item in cart_items)
    shipping = 0 if subtotal >= app.config['FREE_SHIPPING_THRESHOLD'] else app.config['SHIPPING_COST']
    total = subtotal + shipping
    
    return render_template('shop/checkout.html',
                         cart_items=cart_items,
                         subtotal=subtotal,
                         shipping=shipping,
                         total=total,
                         stripe_public_key=app.config.get('STRIPE_PUBLIC_KEY'))

@app.route('/api/checkout/create-payment-intent', methods=['POST'])
def create_payment_intent():
    try:
        data = request.get_json()
        amount = int(get_cart_total() * 100)
        
        intent = stripe.PaymentIntent.create(
            amount=amount,
            currency='inr',
            metadata={'integration_check': 'accept_a_payment'}
        )
        
        return jsonify({
            'clientSecret': intent.client_secret
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 403

@app.route('/api/checkout/complete', methods=['POST'])
def complete_checkout():
    data = request.get_json()
    
    order = Order(
        order_number=generate_order_number(),
        user_id=current_user.id if current_user.is_authenticated else None,
        status='processing',
        total_amount=data.get('total_amount'),
        shipping_amount=data.get('shipping_amount', 0),
        shipping_first_name=data.get('first_name'),
        shipping_last_name=data.get('last_name'),
        shipping_email=data.get('email'),
        shipping_phone=data.get('phone'),
        shipping_address_line1=data.get('address_line1'),
        shipping_address_line2=data.get('address_line2'),
        shipping_city=data.get('city'),
        shipping_state=data.get('state'),
        shipping_postal_code=data.get('postal_code'),
        payment_method='card',
        payment_status='paid',
        stripe_payment_intent_id=data.get('payment_intent_id')
    )
    
    db.session.add(order)
    
    cart = get_cart()
    for item in cart:
        variant = ProductVariant.query.get(item['variant_id'])
        if variant:
            order_item = OrderItem(
                order=order,
                product_id=variant.product_id,
                variant_id=variant.id,
                quantity=item['quantity'],
                price=variant.get_price()
            )
            db.session.add(order_item)
            
            variant.stock_quantity -= item['quantity']
    
    db.session.commit()
    
    session['cart'] = []
    session.modified = True
    
    return jsonify({
        'success': True,
        'order_number': order.order_number
    })

@app.route('/order-confirmation/<order_number>')
def order_confirmation(order_number):
    order = Order.query.filter_by(order_number=order_number).first_or_404()
    return render_template('shop/order_confirmation.html', order=order)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        username = request.form.get('username')
        password = request.form.get('password')
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'error')
            return redirect(url_for('register'))
        
        user = User(
            email=email,
            username=username,
            first_name=request.form.get('first_name'),
            last_name=request.form.get('last_name')
        )
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        login_user(user)
        flash('Registration successful!', 'success')
        return redirect(url_for('index'))
    
    return render_template('auth/register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password):
            login_user(user, remember=request.form.get('remember'))
            next_page = request.args.get('next')
            return redirect(next_page if next_page else url_for('index'))
        else:
            flash('Invalid email or password', 'error')
    
    return render_template('auth/login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/account')
@login_required
def account():
    orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all()
    return render_template('account/dashboard.html', orders=orders)

@app.route('/wishlist')
@login_required
def wishlist():
    wishlist_items = WishlistItem.query.filter_by(user_id=current_user.id).all()
    return render_template('account/wishlist.html', wishlist_items=wishlist_items)

@app.route('/api/wishlist/add', methods=['POST'])
@login_required
def add_to_wishlist():
    data = request.get_json()
    product_id = data.get('product_id')
    
    existing = WishlistItem.query.filter_by(user_id=current_user.id, product_id=product_id).first()
    
    if existing:
        return jsonify({'success': False, 'message': 'Already in wishlist'}), 400
    
    wishlist_item = WishlistItem(user_id=current_user.id, product_id=product_id)
    db.session.add(wishlist_item)
    db.session.commit()
    
    wishlist_count = WishlistItem.query.filter_by(user_id=current_user.id).count()
    
    return jsonify({'success': True, 'wishlist_count': wishlist_count})

@app.route('/api/wishlist/remove', methods=['POST'])
@login_required
def remove_from_wishlist():
    data = request.get_json()
    product_id = data.get('product_id')
    
    wishlist_item = WishlistItem.query.filter_by(user_id=current_user.id, product_id=product_id).first()
    
    if wishlist_item:
        db.session.delete(wishlist_item)
        db.session.commit()
    
    wishlist_count = WishlistItem.query.filter_by(user_id=current_user.id).count()
    
    return jsonify({'success': True, 'wishlist_count': wishlist_count})

@app.route('/rewards')
def rewards():
    return render_template('shop/rewards.html')

@app.route('/api/newsletter/subscribe', methods=['POST'])
def newsletter_subscribe():
    data = request.get_json()
    email = data.get('email')
    
    if not email:
        return jsonify({'success': False, 'message': 'Email required'}), 400
    
    existing = Newsletter.query.filter_by(email=email).first()
    
    if existing:
        if not existing.is_active:
            existing.is_active = True
            db.session.commit()
        return jsonify({'success': True, 'message': 'Already subscribed'})
    
    subscriber = Newsletter(email=email)
    db.session.add(subscriber)
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'Subscribed successfully'})

@app.route('/search')
def search():
    query = request.args.get('q', '')
    products = Product.query.filter(
        Product.is_published == True,
        Product.name.ilike(f'%{query}%')
    ).limit(20).all()
    
    return render_template('shop/search_results.html', products=products, query=query)

@app.route('/api/search')
def api_search():
    query = request.args.get('q', '')
    products = Product.query.filter(
        Product.is_published == True,
        Product.name.ilike(f'%{query}%')
    ).limit(10).all()
    
    results = []
    for product in products:
        results.append({
            'id': product.id,
            'name': product.name,
            'slug': product.slug,
            'price': product.base_price,
            'image': product.get_main_image()
        })
    
    return jsonify(results)

@app.route('/admin')
@login_required
def admin_dashboard():
    if not current_user.is_admin:
        flash('Access denied', 'error')
        return redirect(url_for('index'))
    
    total_orders = Order.query.count()
    total_revenue = db.session.query(db.func.sum(Order.total_amount)).scalar() or 0
    total_products = Product.query.count()
    pending_orders = Order.query.filter_by(status='pending').count()
    
    recent_orders = Order.query.order_by(Order.created_at.desc()).limit(10).all()
    low_stock_products = db.session.query(Product, db.func.sum(ProductVariant.stock_quantity).label('total_stock')).join(ProductVariant).group_by(Product.id).having(db.func.sum(ProductVariant.stock_quantity) < 10).limit(10).all()
    
    return render_template('admin/dashboard.html',
                         total_orders=total_orders,
                         total_revenue=total_revenue,
                         total_products=total_products,
                         pending_orders=pending_orders,
                         recent_orders=recent_orders,
                         low_stock_products=low_stock_products)

@app.route('/admin/products')
@login_required
def admin_products():
    if not current_user.is_admin:
        flash('Access denied', 'error')
        return redirect(url_for('index'))
    
    page = request.args.get('page', 1, type=int)
    products = Product.query.order_by(Product.created_at.desc()).paginate(page=page, per_page=20, error_out=False)
    
    return render_template('admin/products.html', products=products)

@app.route('/admin/orders')
@login_required
def admin_orders():
    if not current_user.is_admin:
        flash('Access denied', 'error')
        return redirect(url_for('index'))
    
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status')
    
    query = Order.query
    if status_filter:
        query = query.filter_by(status=status_filter)
    
    orders = query.order_by(Order.created_at.desc()).paginate(page=page, per_page=20, error_out=False)
    
    return render_template('admin/orders.html', orders=orders, status_filter=status_filter)

@app.route('/admin/order/<int:order_id>')
@login_required
def admin_order_detail(order_id):
    if not current_user.is_admin:
        flash('Access denied', 'error')
        return redirect(url_for('index'))
    
    order = Order.query.get_or_404(order_id)
    return render_template('admin/order_detail.html', order=order)

@app.route('/admin/order/<int:order_id>/update-status', methods=['POST'])
@login_required
def admin_update_order_status(order_id):
    if not current_user.is_admin:
        return jsonify({'success': False, 'message': 'Access denied'}), 403
    
    order = Order.query.get_or_404(order_id)
    new_status = request.form.get('status')
    
    order.status = new_status
    db.session.commit()
    
    flash('Order status updated', 'success')
    return redirect(url_for('admin_order_detail', order_id=order_id))

@app.errorhandler(404)
def not_found(e):
    return render_template('errors/404.html'), 404

@app.errorhandler(500)
def server_error(e):
    return render_template('errors/500.html'), 500

with app.app_context():
    db.create_all()
    
    admin = User.query.filter_by(email='admin@ptsquad.com').first()
    if not admin:
        admin = User(
            email='admin@ptsquad.com',
            username='admin',
            first_name='Admin',
            last_name='User',
            is_admin=True
        )
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()
        print('Admin user created: admin@ptsquad.com / admin123')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
