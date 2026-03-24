from flask import Blueprint, render_template
from flask_login import login_required
from models import Product, Category, Supplier, Order

bp = Blueprint('dashboard', __name__)

@bp.route('/')
@bp.route('/dashboard')
@login_required
def index():
    total_products = Product.query.count()
    total_categories = Category.query.count()
    total_suppliers = Supplier.query.count()
    
    # Low stock alert
    low_stock_products = Product.query.filter(Product.quantity <= Product.min_stock_level).all()
    low_stock_count = len(low_stock_products)
    
    # Recent activity
    recent_orders = Order.query.order_by(Order.date.desc()).limit(5).all()
    
    return render_template('dashboard/index.html',
                           total_products=total_products,
                           total_categories=total_categories,
                           total_suppliers=total_suppliers,
                           low_stock_count=low_stock_count,
                           low_stock_products=low_stock_products,
                           recent_orders=recent_orders)
