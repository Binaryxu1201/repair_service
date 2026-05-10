from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    phone = db.Column(db.String(20))
    email = db.Column(db.String(120))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    __mapper_args__ = {
        'polymorphic_identity': 'user',
        'polymorphic_on': role
    }

class Customer(User):
    __tablename__ = 'customers'
    id = db.Column(db.Integer, db.ForeignKey('user.id'), primary_key=True)
    orders = db.relationship('WorkOrder', back_populates='customer', foreign_keys='WorkOrder.customer_id')

    __mapper_args__ = {
        'polymorphic_identity': 'customer'
    }

class Repairman(User):
    __tablename__ = 'repairmen'
    id = db.Column(db.Integer, db.ForeignKey('user.id'), primary_key=True)
    orders = db.relationship('WorkOrder', back_populates='repairman', foreign_keys='WorkOrder.repairman_id')

    __mapper_args__ = {
        'polymorphic_identity': 'repairman'
    }

class Admin(User):
    __tablename__ = 'admins'
    id = db.Column(db.Integer, db.ForeignKey('user.id'), primary_key=True)

    __mapper_args__ = {
        'polymorphic_identity': 'admin'
    }

class WorkOrder(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), default='pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    
    customer_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    repairman_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    
    customer = db.relationship('Customer', back_populates='orders', foreign_keys=[customer_id])
    repairman = db.relationship('Repairman', back_populates='orders', foreign_keys=[repairman_id])
    
    rating = db.Column(db.Integer)
    comment = db.Column(db.Text)
    payment_status = db.Column(db.String(20), default='unpaid')
    amount = db.Column(db.Float, default=0)
