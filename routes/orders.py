from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import Order, OrderItem, Product
from extensions import db

bp = Blueprint('orders', __name__, url_prefix='/orders')

@bp.route('/')
@login_required
def index():
    orders = Order.query.order_by(Order.date.desc()).all()
    return render_template('orders/index.html', orders=orders)

@bp.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    products = Product.query.filter(Product.quantity > 0).all()
    if request.method == 'POST':
        product_ids = request.form.getlist('product_id[]')
        quantities = request.form.getlist('quantity[]')
        
        if not product_ids:
            flash('Please select at least one product.', 'warning')
            return redirect(url_for('orders.add'))
            
        order = Order(user_id=current_user.id)
        db.session.add(order)
        db.session.flush()
        
        total_amount = 0
        for pid, qty_str in zip(product_ids, quantities):
            if not qty_str or int(qty_str) <= 0:
                continue
            qty = int(qty_str)
            product = Product.query.get(pid)
            if product and product.quantity >= qty:
                item = OrderItem(order_id=order.id, product_id=product.id, quantity=qty, price=product.price)
                db.session.add(item)
                product.quantity -= qty # Decrease stock
                total_amount += (product.price * qty)
            else:
                flash(f'Insufficient stock for {product.name if product else "Unknown"}.', 'danger')
                db.session.rollback()
                return redirect(url_for('orders.add'))
                
        if total_amount == 0:
            flash('Order empty.', 'warning')
            db.session.rollback()
            return redirect(url_for('orders.add'))
            
        order.total_amount = total_amount
        db.session.commit()
        flash('Order created successfully.', 'success')
        return redirect(url_for('orders.index'))
        
    return render_template('orders/add.html', products=products)

@bp.route('/<int:id>')
@login_required
def view(id):
    order = Order.query.get_or_404(id)
    return render_template('orders/view.html', order=order)

@bp.route('/status/<int:id>', methods=['POST'])
@login_required
def update_status(id):
    order = Order.query.get_or_404(id)
    status = request.form.get('status')
    if status in ['Pending', 'Completed', 'Cancelled']:
        order.status = status
        db.session.commit()
        flash('Order status updated.', 'success')
    return redirect(url_for('orders.view', id=order.id))

@bp.route('/delete/<int:id>', methods=['POST'])
@login_required
def delete(id):
    order = Order.query.get_or_404(id)
    if order.status != 'Completed' and order.status != 'Cancelled':
        for item in order.items:
            product = Product.query.get(item.product_id)
            if product:
                product.quantity += item.quantity
    
    db.session.delete(order)
    db.session.commit()
    flash('Order deleted successfully.', 'success')
    return redirect(url_for('orders.index'))
