from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from flask_pymongo import PyMongo
from bson.objectid import ObjectId
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os
# Add this at the top of app.py with other imports
monthNames = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

# ============================================
# CREATE APP
# ============================================

app = Flask(__name__)

# Secret Key
app.secret_key = os.urandom(32).hex()

# MongoDB Configuration
MONGO_URI = "mongodb+srv://userx0380_db_user:VPWyFIyD6pzmztbG@cluster0.1n6fhdi.mongodb.net/smart_dashboard?retryWrites=true&w=majority"
# For local: MONGO_URI = "mongodb://localhost:27017/smart_dashboard"

app.config["MONGO_URI"] = "mongodb+srv://userx0380_db_user:VPWyFIyD6pzmztbG@cluster0.1n6fhdi.mongodb.net/smart_dashboard?retryWrites=true&w=majority"

# ============================================
# CONNECT TO MONGODB
# ============================================

print("=" * 60)
print("Smart SaaS Dashboard - Starting...")
print("=" * 60)

try:
    mongo = PyMongo(app)
    db = mongo.db
    mongo.cx.admin.command('ping')
    print("✅ MongoDB Connected Successfully!")
    print(f"   Database: {db.name}")
    print("=" * 60)
except Exception as e:
    print(f"❌ MongoDB Connection Failed: {e}")
    print("=" * 60)
    exit()

# ============================================
# ROUTES - AUTHENTICATION
# ============================================

@app.route('/login', methods=['GET', 'POST'])
def login():
    # If already logged in, go to dashboard
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        
        if not email or not password:
            return render_template('login.html', error="Please fill all fields")
        
        try:
            user = db.users.find_one({"email": email})
        except Exception as e:
            return render_template('login.html', error=f"Database error: {str(e)}")
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = str(user['_id'])
            session['username'] = user['username']
            return redirect(url_for('dashboard'))
        
        return render_template('login.html', error="Invalid email or password")
    
    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    # If already logged in, go to dashboard
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        
        if not username or not email or not password:
            return render_template('register.html', error="All fields required")
        
        if len(password) < 6:
            return render_template('register.html', error="Password must be 6+ characters")
        
        try:
            existing = db.users.find_one({"$or": [{"email": email}, {"username": username}]})
            if existing:
                return render_template('register.html', error="Email or username already taken")
            
            hashed = generate_password_hash(password)
            db.users.insert_one({
                "username": username,
                "email": email,
                "password": hashed,
                "created_at": datetime.utcnow()
            })
            
            return redirect(url_for('login'))
            
        except Exception as e:
            return render_template('register.html', error=f"Database error: {str(e)}")
    
    return render_template('register.html')


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# ============================================
# ROUTES - MAIN PAGES
# ============================================

@app.route('/')
def index():
    """Home page - redirect based on login status"""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    else:
        return redirect(url_for('login'))


@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    try:
        total_users = db.users.count_documents({})
    except:
        total_users = 0
    
    try:
        total_orders = db.orders.count_documents({})
    except:
        total_orders = 0
    
    total_sales = 0
    recent_orders = []
    
    try:
        total_sales = sum([o.get('amount', 0) for o in db.orders.find()])
        recent_orders = list(db.orders.find().sort('created_at', -1).limit(5))
        for o in recent_orders:
            o['_id'] = str(o['_id'])
    except:
        pass
    
    return render_template('index.html', 
                         username=session.get('username'),
                         total_users=total_users,
                         total_orders=total_orders,
                         total_sales=total_sales,
                         recent_orders=recent_orders)


@app.route('/users')
def users():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    try:
        all_users = list(db.users.find({}, {'password': 0}).sort('created_at', -1))
        for user in all_users:
            user['_id'] = str(user['_id'])
    except:
        all_users = []
    
    return render_template('users.html', 
                         users=all_users, 
                         username=session.get('username'))


@app.route('/orders', methods=['GET', 'POST'])
def orders():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        try:
            amount = float(request.form.get('amount', 0))
            status = request.form.get('status', 'pending')
            customer = request.form.get('customer', '')
            
            # Ensure created_at is a proper datetime object
            db.orders.insert_one({
                'amount': amount,
                'status': status,
                'customer': customer,
                'created_at': datetime.utcnow(),  # Proper Date object
                'updated_at': datetime.utcnow(),
                'user_id': session['user_id']
            })
            return redirect(url_for('orders'))
        except Exception as e:
            return render_template('orders.html', 
                                 error=str(e), 
                                 username=session.get('username'))
    
    try:
        all_orders = list(db.orders.find().sort('created_at', -1))
        for order in all_orders:
            order['_id'] = str(order['_id'])
    except:
        all_orders = []
    
    return render_template('orders.html', 
                         orders=all_orders, 
                         username=session.get('username'))


@app.route('/analytics')
def analytics():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    try:
        total_users = db.users.count_documents({})
        total_orders = db.orders.count_documents({})
        
        all_orders = list(db.orders.find())
        total_sales = sum([o.get('amount', 0) for o in all_orders])
        avg_order_value = total_sales / total_orders if total_orders > 0 else 0
        
        # Fix: Ensure all orders have proper created_at dates
        # Update old orders that might have string dates or missing dates
        for order in all_orders:
            if 'created_at' not in order or not isinstance(order.get('created_at'), datetime):
                db.orders.update_one(
                    {'_id': order['_id']},
                    {'$set': {'created_at': datetime.utcnow()}}
                )
        
        # Get available years from actual order dates
        years_pipeline = [
            {'$match': {'created_at': {'$exists': True, '$type': 'date'}}},
            {'$group': {'_id': {'$year': '$created_at'}}},
            {'$sort': {'_id': 1}}
        ]
        years_result = list(db.orders.aggregate(years_pipeline))
        available_years = [y['_id'] for y in years_result] if years_result else [datetime.utcnow().year]
        current_year = datetime.utcnow().year
        if current_year not in available_years:
            available_years.append(current_year)
        available_years.sort()
        
        # Monthly data - only use valid dates
        monthly_pipeline = [
            {'$match': {'created_at': {'$exists': True, '$type': 'date'}}},
            {'$group': {
                '_id': {
                    'year': {'$year': '$created_at'},
                    'month': {'$month': '$created_at'}
                },
                'count': {'$sum': 1},
                'sales': {'$sum': '$amount'}
            }},
            {'$sort': {'_id.year': 1, '_id.month': 1}}
        ]
        monthly_result = list(db.orders.aggregate(monthly_pipeline))
        
        monthly_orders_data = []
        monthly_sales_data = []
        for item in monthly_result:
            year = item['_id']['year']
            month = item['_id']['month']
            monthly_orders_data.append({'year': year, 'month': month, 'count': item['count']})
            monthly_sales_data.append({'year': year, 'month': month, 'sales': item['sales']})
        
        # Yearly data
        yearly_pipeline = [
            {'$match': {'created_at': {'$exists': True, '$type': 'date'}}},
            {'$group': {
                '_id': {'$year': '$created_at'},
                'count': {'$sum': 1},
                'sales': {'$sum': '$amount'}
            }},
            {'$sort': {'_id': 1}}
        ]
        yearly_result = list(db.orders.aggregate(yearly_pipeline))
        
        yearly_orders_data = [{'year': y['_id'], 'count': y['count']} for y in yearly_result]
        yearly_sales_data = [{'year': y['_id'], 'sales': y['sales']} for y in yearly_result]
        
        # All time monthly trend
        all_time_data = []
        for item in monthly_result:
            year = item['_id']['year']
            month = item['_id']['month']
            all_time_data.append({
                'label': f"{monthNames[month-1]} {year}",
                'orders': item['count'],
                'sales': item['sales']
            })
        
    except Exception as e:
        print(f"Analytics error: {e}")
        total_users = 0
        total_orders = 0
        total_sales = 0
        avg_order_value = 0
        available_years = [datetime.utcnow().year]
        current_year = datetime.utcnow().year
        monthly_orders_data = []
        monthly_sales_data = []
        yearly_orders_data = []
        yearly_sales_data = []
        all_time_data = []
    
    return render_template('analytics.html',
                         total_users=total_users,
                         total_orders=total_orders,
                         total_sales=total_sales,
                         avg_order_value=avg_order_value,
                         available_years=available_years,
                         current_year=current_year,
                         monthly_orders_data=monthly_orders_data,
                         monthly_sales_data=monthly_sales_data,
                         yearly_orders_data=yearly_orders_data,
                         yearly_sales_data=yearly_sales_data,
                         all_time_data=all_time_data,
                         username=session.get('username'))



@app.route('/settings', methods=['GET', 'POST'])
def settings():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        try:
            current_password = request.form.get('current_password')
            new_password = request.form.get('new_password')
            confirm_password = request.form.get('confirm_password')
            
            user = db.users.find_one({'_id': ObjectId(session['user_id'])})
            
            if not check_password_hash(user['password'], current_password):
                return render_template('settings.html', 
                                     error="Current password is incorrect", 
                                     username=session.get('username'))
            
            if new_password != confirm_password:
                return render_template('settings.html', 
                                     error="New passwords do not match", 
                                     username=session.get('username'))
            
            if len(new_password) < 6:
                return render_template('settings.html', 
                                     error="Password must be at least 6 characters", 
                                     username=session.get('username'))
            
            hashed = generate_password_hash(new_password)
            db.users.update_one(
                {'_id': ObjectId(session['user_id'])},
                {'$set': {'password': hashed}}
            )
            
            return render_template('settings.html', 
                                 success="Password updated successfully", 
                                 username=session.get('username'))
            
        except Exception as e:
            return render_template('settings.html', 
                                 error=str(e), 
                                 username=session.get('username'))
    
    return render_template('settings.html', 
                         username=session.get('username'))

# ============================================
# API ROUTES
# ============================================

@app.route('/api/stats')
def api_stats():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        total_users = db.users.count_documents({})
    except:
        total_users = 0
    
    try:
        total_orders = db.orders.count_documents({})
    except:
        total_orders = 0
    
    total_sales = 0
    recent_orders = []
    
    try:
        total_sales = sum([o.get('amount', 0) for o in db.orders.find()])
        recent_orders = list(db.orders.find().sort('created_at', -1).limit(5))
        for o in recent_orders:
            o['_id'] = str(o['_id'])
    except:
        pass
    
    return jsonify({
        "total_users": total_users,
        "total_orders": total_orders,
        "total_sales": total_sales,
        "recent_orders": recent_orders
    })
    
@app.route('/api/order/update-status', methods=['POST'])
def update_order_status():
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Unauthorized'}), 401
    
    try:
        data = request.get_json()
        order_id = data.get('order_id')
        new_status = data.get('status')
        
        if not order_id or not new_status:
            return jsonify({'success': False, 'error': 'Missing data'}), 400
        
        # Valid statuses
        valid_statuses = ['pending', 'processing', 'shipped', 'delivered', 'completed', 'cancelled']
        if new_status not in valid_statuses:
            return jsonify({'success': False, 'error': 'Invalid status'}), 400
        
        result = db.orders.update_one(
            {'_id': ObjectId(order_id)},
            {'$set': {'status': new_status, 'updated_at': datetime.utcnow()}}
        )
        
        if result.matched_count == 0:
            return jsonify({'success': False, 'error': 'Order not found'}), 404
        
        return jsonify({'success': True, 'message': 'Status updated'})
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================
# MAIN
# ============================================

if __name__ == '__main__':
    print("\n🚀 Server running at http://127.0.0.1:5000\n")
    app.run(debug=True, host='0.0.0.0', port=5000)