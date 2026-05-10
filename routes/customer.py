from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models import db, WorkOrder, User
from datetime import datetime

customer_bp = Blueprint('customer', __name__)

def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        from flask import session
        if 'user_id' not in session or session.get('role') != 'customer':
            flash('请先登录', 'error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

@customer_bp.route('/customer/dashboard')
@login_required
def dashboard():
    user_id = session.get('user_id')
    orders = WorkOrder.query.filter_by(customer_id=user_id).order_by(WorkOrder.created_at.desc()).all()
    return render_template('customer/dashboard.html', orders=orders)

@customer_bp.route('/customer/create_order', methods=['GET', 'POST'])
@login_required
def create_order():
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        
        order = WorkOrder(
            title=title,
            description=description,
            customer_id=session.get('user_id'),
            status='pending'
        )
        
        db.session.add(order)
        db.session.commit()
        
        flash('工单提交成功', 'success')
        return redirect(url_for('customer.dashboard'))
    
    return render_template('customer/create_order.html')

@customer_bp.route('/customer/orders')
@login_required
def orders():
    user_id = session.get('user_id')
    status = request.args.get('status')
    
    if status:
        orders = WorkOrder.query.filter_by(customer_id=user_id, status=status).order_by(WorkOrder.created_at.desc()).all()
    else:
        orders = WorkOrder.query.filter_by(customer_id=user_id).order_by(WorkOrder.created_at.desc()).all()
    
    return render_template('customer/orders.html', orders=orders, status=status)

@customer_bp.route('/customer/order/<int:order_id>')
@login_required
def order_detail(order_id):
    order = WorkOrder.query.get_or_404(order_id)
    if order.customer_id != session.get('user_id'):
        flash('无权查看此工单', 'error')
        return redirect(url_for('customer.dashboard'))
    
    return render_template('customer/order_detail.html', order=order)

@customer_bp.route('/customer/order/<int:order_id>/rate', methods=['POST'])
@login_required
def rate_order(order_id):
    order = WorkOrder.query.get_or_404(order_id)
    if order.customer_id != session.get('user_id'):
        flash('无权操作此工单', 'error')
        return redirect(url_for('customer.dashboard'))
    
    rating = request.form.get('rating')
    comment = request.form.get('comment')
    
    order.rating = int(rating)
    order.comment = comment
    db.session.commit()
    
    flash('评价成功', 'success')
    return redirect(url_for('customer.order_detail', order_id=order_id))

@customer_bp.route('/customer/order/<int:order_id>/pay', methods=['POST'])
@login_required
def pay_order(order_id):
    order = WorkOrder.query.get_or_404(order_id)
    if order.customer_id != session.get('user_id'):
        flash('无权操作此工单', 'error')
        return redirect(url_for('customer.dashboard'))
    
    order.payment_status = 'paid'
    db.session.commit()
    
    flash('支付成功', 'success')
    return redirect(url_for('customer.order_detail', order_id=order_id))
