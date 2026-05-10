from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models import db, WorkOrder
from datetime import datetime

repairman_bp = Blueprint('repairman', __name__)

def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'repairman':
            flash('请先登录', 'error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

@repairman_bp.route('/repairman/dashboard')
@login_required
def dashboard():
    user_id = session.get('user_id')
    pending_orders = WorkOrder.query.filter_by(status='pending').all()
    my_orders = WorkOrder.query.filter_by(repairman_id=user_id).order_by(WorkOrder.created_at.desc()).all()
    return render_template('repairman/dashboard.html', pending_orders=pending_orders, my_orders=my_orders)

@repairman_bp.route('/repairman/accept/<int:order_id>')
@login_required
def accept_order(order_id):
    order = WorkOrder.query.get_or_404(order_id)
    if order.status != 'pending':
        flash('该工单已被接取', 'error')
        return redirect(url_for('repairman.dashboard'))
    
    order.repairman_id = session.get('user_id')
    order.status = 'accepted'
    db.session.commit()
    
    flash('工单接取成功', 'success')
    return redirect(url_for('repairman.dashboard'))

@repairman_bp.route('/repairman/order/<int:order_id>/start')
@login_required
def start_repair(order_id):
    order = WorkOrder.query.get_or_404(order_id)
    if order.repairman_id != session.get('user_id'):
        flash('无权操作此工单', 'error')
        return redirect(url_for('repairman.dashboard'))
    
    order.status = 'repairing'
    order.updated_at = datetime.utcnow()
    db.session.commit()
    
    flash('开始维修', 'success')
    return redirect(url_for('repairman.dashboard'))

@repairman_bp.route('/repairman/order/<int:order_id>/complete', methods=['POST'])
@login_required
def complete_repair(order_id):
    order = WorkOrder.query.get_or_404(order_id)
    if order.repairman_id != session.get('user_id'):
        flash('无权操作此工单', 'error')
        return redirect(url_for('repairman.dashboard'))
    
    amount = request.form.get('amount')
    order.status = 'completed'
    order.completed_at = datetime.utcnow()
    order.amount = float(amount) if amount else 0
    order.updated_at = datetime.utcnow()
    db.session.commit()
    
    flash('维修完成', 'success')
    return redirect(url_for('repairman.dashboard'))

@repairman_bp.route('/repairman/orders')
@login_required
def orders():
    user_id = session.get('user_id')
    status = request.args.get('status')
    
    query = WorkOrder.query.filter_by(repairman_id=user_id)
    if status:
        query = query.filter_by(status=status)
    
    orders = query.order_by(WorkOrder.created_at.desc()).all()
    return render_template('repairman/orders.html', orders=orders, status=status)
