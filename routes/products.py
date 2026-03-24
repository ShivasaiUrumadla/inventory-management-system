from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from models import Product, Category, Supplier
from extensions import db

bp = Blueprint('products', __name__, url_prefix='/products')

@bp.route('/')
@login_required
def index():
    products = Product.query.all()
    return render_template('products/index.html', products=products)

@bp.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    if request.method == 'POST':
        name = request.form.get('name')
        category_id = request.form.get('category_id')
        supplier_id = request.form.get('supplier_id')
        price = request.form.get('price')
        quantity = request.form.get('quantity')
        min_stock_level = request.form.get('min_stock_level', 5)

        product = Product(name=name, category_id=category_id, supplier_id=supplier_id,
                          price=price, quantity=quantity, min_stock_level=min_stock_level)
        db.session.add(product)
        db.session.commit()
        flash('Product added successfully.', 'success')
        return redirect(url_for('products.index'))
        
    categories = Category.query.all()
    suppliers = Supplier.query.all()
    return render_template('products/add.html', categories=categories, suppliers=suppliers)

@bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit(id):
    product = Product.query.get_or_404(id)
    if request.method == 'POST':
        product.name = request.form.get('name')
        product.category_id = request.form.get('category_id')
        product.supplier_id = request.form.get('supplier_id')
        product.price = request.form.get('price')
        product.quantity = request.form.get('quantity')
        product.min_stock_level = request.form.get('min_stock_level', 5)
        db.session.commit()
        flash('Product updated successfully.', 'success')
        return redirect(url_for('products.index'))
        
    categories = Category.query.all()
    suppliers = Supplier.query.all()
    return render_template('products/edit.html', product=product, categories=categories, suppliers=suppliers)

@bp.route('/delete/<int:id>', methods=['POST'])
@login_required
def delete(id):
    product = Product.query.get_or_404(id)
    if product.order_items.count() > 0:
        flash('Cannot delete product that is part of an order.', 'danger')
    else:
        db.session.delete(product)
        db.session.commit()
        flash('Product deleted successfully.', 'success')
    return redirect(url_for('products.index'))

@bp.route('/stock/<int:id>', methods=['POST'])
@login_required
def adjust_stock(id):
    product = Product.query.get_or_404(id)
    adjustment = int(request.form.get('adjustment', 0))
    action = request.form.get('action')
    
    if action == 'increase':
        product.quantity += adjustment
    elif action == 'decrease':
        if product.quantity >= adjustment:
            product.quantity -= adjustment
        else:
            flash('Cannot decrease below zero.', 'danger')
            return redirect(url_for('products.index'))
            
    db.session.commit()
    flash(f'Stock updated for {product.name}.', 'success')
    return redirect(url_for('products.index'))
