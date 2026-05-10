from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models import db, User, Customer, Repairman, Admin
from werkzeug.security import generate_password_hash, check_password_hash

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('auth.dashboard'))
    return redirect(url_for('auth.login'))

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            session['username'] = user.username
            session['role'] = user.role
            
            if user.role == 'customer':
                return redirect(url_for('customer.dashboard'))
            elif user.role == 'repairman':
                return redirect(url_for('repairman.dashboard'))
            elif user.role == 'admin':
                return redirect(url_for('admin.dashboard'))
        else:
            flash('用户名或密码错误', 'error')
    
    return render_template('login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        role = request.form.get('role', 'customer')
        phone = request.form.get('phone')
        email = request.form.get('email')
        
        if User.query.filter_by(username=username).first():
            flash('用户名已存在', 'error')
            return redirect(url_for('auth.register'))
        
        hashed_password = generate_password_hash(password)
        
        if role == 'customer':
            user = Customer(username=username, password=hashed_password, role=role, phone=phone, email=email)
        elif role == 'repairman':
            user = Repairman(username=username, password=hashed_password, role=role, phone=phone, email=email)
        elif role == 'admin':
            user = Admin(username=username, password=hashed_password, role=role, phone=phone, email=email)
        
        db.session.add(user)
        db.session.commit()
        
        flash('注册成功，请登录', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('register.html')

@auth_bp.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    role = session.get('role')
    if role == 'customer':
        return redirect(url_for('customer.dashboard'))
    elif role == 'repairman':
        return redirect(url_for('repairman.dashboard'))
    elif role == 'admin':
        return redirect(url_for('admin.dashboard'))
    
    return redirect(url_for('auth.login'))

@auth_bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('auth.login'))
