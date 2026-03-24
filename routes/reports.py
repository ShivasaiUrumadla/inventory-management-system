from flask import Blueprint, render_template, jsonify
from flask_login import login_required
from models import Order
from extensions import db
from sqlalchemy import func

bp = Blueprint('reports', __name__, url_prefix='/reports')

@bp.route('/')
@login_required
def index():
    return render_template('reports/index.html')

@bp.route('/api/sales_data')
@login_required
def sales_data():
    results = db.session.query(
        func.date(Order.date).label('date'),
        func.sum(Order.total_amount).label('total')
    ).group_by(func.date(Order.date)).order_by(func.date(Order.date)).limit(30).all()
    
    labels = [str(r.date) for r in results]
    data = [float(r.total) for r in results]
    
    return jsonify({'labels': labels, 'data': data})
