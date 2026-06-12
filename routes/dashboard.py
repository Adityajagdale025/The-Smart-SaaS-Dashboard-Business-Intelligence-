from flask import render_template, jsonify, session, redirect, url_for
from . import dashboard_bp
from app import db

@dashboard_bp.route('/')
def index():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    return render_template('index.html')

@dashboard_bp.route('/api/stats')
def stats():
    total_users = db.users.count_documents({})
    total_orders = db.orders.count_documents({})
    total_sales = sum([o.get('amount', 0) for o in db.orders.find()])
    recent_orders = list(db.orders.find().sort("_id", -1).limit(5))
    
    return jsonify({
        "total_users": total_users,
        "total_orders": total_orders,
        "total_sales": total_sales,
        "recent_orders": recent_orders
    })