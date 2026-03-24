from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from models import Supplier
from extensions import db

bp = Blueprint('suppliers', __name__, url_prefix='/suppliers')

@bp.route('/')
@login_required
def index():
    suppliers = Supplier.query.all()
    return render_template('suppliers/index.html', suppliers=suppliers)

@bp.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    if request.method == 'POST':
        name = request.form.get('name')
        phone = request.form.get('phone')
        email = request.form.get('email')
        address = request.form.get('address')
        
        supplier = Supplier(name=name, phone=phone, email=email, address=address)
        db.session.add(supplier)
        db.session.commit()
        flash('Supplier added successfully.', 'success')
        return redirect(url_for('suppliers.index'))
    return render_template('suppliers/add.html')

@bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit(id):
    supplier = Supplier.query.get_or_404(id)
    if request.method == 'POST':
        supplier.name = request.form.get('name')
        supplier.phone = request.form.get('phone')
        supplier.email = request.form.get('email')
        supplier.address = request.form.get('address')
        db.session.commit()
        flash('Supplier updated successfully.', 'success')
        return redirect(url_for('suppliers.index'))
    return render_template('suppliers/edit.html', supplier=supplier)

@bp.route('/delete/<int:id>', methods=['POST'])
@login_required
def delete(id):
    supplier = Supplier.query.get_or_404(id)
    if supplier.products.count() > 0:
        flash('Cannot delete supplier with associated products.', 'danger')
    else:
        db.session.delete(supplier)
        db.session.commit()
        flash('Supplier deleted successfully.', 'success')
    return redirect(url_for('suppliers.index'))
