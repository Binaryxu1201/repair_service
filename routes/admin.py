from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models import db, User, WorkOrder
from datetime import datetime
from werkzeug.security import generate_password_hash

admin_bp = Blueprint('admin', __name__)

def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'admin':
            flash('请先登录', 'error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

@admin_bp.route('/admin/dashboard')
@login_required
def dashboard():
    total_orders = WorkOrder.query.count()
    pending_orders = WorkOrder.query.filter_by(status='pending').count()
    completed_orders = WorkOrder.query.filter_by(status='completed').count()
    total_customers = User.query.filter_by(role='customer').count()
    total_repairmen = User.query.filter_by(role='repairman').count()
    
    stats = {
        'total_orders': total_orders,
        'pending_orders': pending_orders,
        'completed_orders': completed_orders,
        'total_customers': total_customers,
        'total_repairmen': total_repairmen
    }
    
    return render_template('admin/dashboard.html', stats=stats)

@admin_bp.route('/admin/repairmen')
@login_required
def repairmen():
    repairmen = User.query.filter_by(role='repairman').all()
    return render_template('admin/repairmen.html', repairmen=repairmen)

@admin_bp.route('/admin/repairman/add', methods=['POST'])
@login_required
def add_repairman():
    username = request.form.get('username')
    password = request.form.get('password')
    phone = request.form.get('phone')
    email = request.form.get('email')
    
    if User.query.filter_by(username=username).first():
        flash('用户名已存在', 'error')
        return redirect(url_for('admin.repairmen'))
    
    repairman = User(
        username=username,
        password=generate_password_hash(password),
        role='repairman',
        phone=phone,
        email=email
    )
    
    db.session.add(repairman)
    db.session.commit()
    
    flash('维修人员添加成功', 'success')
    return redirect(url_for('admin.repairmen'))

@admin_bp.route('/admin/repairman/<int:user_id>/edit', methods=['POST'])
@login_required
def edit_repairman(user_id):
    repairman = User.query.get_or_404(user_id)
    repairman.phone = request.form.get('phone')
    repairman.email = request.form.get('email')
    
    new_password = request.form.get('password')
    if new_password:
        repairman.password = generate_password_hash(new_password)
    
    db.session.commit()
    
    flash('维修人员信息更新成功', 'success')
    return redirect(url_for('admin.repairmen'))

@admin_bp.route('/admin/repairman/<int:user_id>/delete')
@login_required
def delete_repairman(user_id):
    repairman = User.query.get_or_404(user_id)
    db.session.delete(repairman)
    db.session.commit()
    
    flash('维修人员删除成功', 'success')
    return redirect(url_for('admin.repairmen'))

@admin_bp.route('/admin/orders')
@login_required
def orders():
    status = request.args.get('status')
    
    if status:
        orders = WorkOrder.query.filter_by(status=status).order_by(WorkOrder.created_at.desc()).all()
    else:
        orders = WorkOrder.query.order_by(WorkOrder.created_at.desc()).all()
    
    return render_template('admin/orders.html', orders=orders, status=status)

@admin_bp.route('/admin/order/<int:order_id>')
@login_required
def order_detail(order_id):
    order = WorkOrder.query.get_or_404(order_id)
    repairmen = User.query.filter_by(role='repairman').all()
    return render_template('admin/order_detail.html', order=order, repairmen=repairmen)

@admin_bp.route('/admin/order/<int:order_id>/assign', methods=['POST'])
@login_required
def assign_order(order_id):
    order = WorkOrder.query.get_or_404(order_id)
    repairman_id = request.form.get('repairman_id')
    
    order.repairman_id = repairman_id
    order.status = 'accepted'
    db.session.commit()
    
    flash('工单分配成功', 'success')
    return redirect(url_for('admin.order_detail', order_id=order_id))

@admin_bp.route('/admin/order/<int:order_id>/delete')
@login_required
def delete_order(order_id):
    order = WorkOrder.query.get_or_404(order_id)
    db.session.delete(order)
    db.session.commit()
    
    flash('工单删除成功', 'success')
    return redirect(url_for('admin.orders'))

@admin_bp.route('/admin/stats')
@login_required
def stats():
    total_orders = WorkOrder.query.count()
    completed_orders = WorkOrder.query.filter_by(status='completed').count()
    paid_orders = WorkOrder.query.filter_by(payment_status='paid').all()
    
    total_revenue = sum(order.amount for order in paid_orders)
    
    orders_by_status = db.session.query(
        WorkOrder.status,
        db.func.count(WorkOrder.id)
    ).group_by(WorkOrder.status).all()
    
    return render_template('admin/stats.html', 
                         total_orders=total_orders,
                         completed_orders=completed_orders,
                         total_revenue=total_revenue,
                         orders_by_status=orders_by_status)
