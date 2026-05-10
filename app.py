from flask import Flask, render_template
from config import Config
from models import db
from routes import auth_bp, customer_bp, repairman_bp, admin_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    db.init_app(app)
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(customer_bp)
    app.register_blueprint(repairman_bp)
    app.register_blueprint(admin_bp)
    
    @app.errorhandler(404)
    def not_found(error):
        return render_template('error.html', error='404 - 页面未找到'), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return render_template('error.html', error='500 - 服务器内部错误'), 500
    
    return app

if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        db.create_all()
        
        from models import Admin
        from werkzeug.security import generate_password_hash
        if not Admin.query.filter_by(username='admin').first():
            admin = Admin(
                username='admin',
                password=generate_password_hash('admin123'),
                role='admin',
                phone='13800000000',
                email='admin@example.com'
            )
            db.session.add(admin)
            db.session.commit()
            print("默认管理员账号已创建: admin / admin123")
    app.run(host='0.0.0.0', port=5000, debug=True)
