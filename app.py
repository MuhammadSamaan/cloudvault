from flask import Flask, redirect, url_for
from extensions import db, login_manager
from models import User
import os

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'cloudvault-secret-key-2024'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cloudvault.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(__file__), 'uploads')
    app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024
    app.config['ALLOWED_EXTENSIONS'] = {
        'txt','pdf','png','jpg','jpeg','gif','doc','docx',
        'xls','xlsx','ppt','pptx','zip','rar','mp4','mp3','csv'
    }

    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'warning'

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    from routes.auth import auth_bp
    from routes.user import user_bp
    from routes.admin import admin_bp

    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(user_bp, url_prefix='/user')
    app.register_blueprint(admin_bp, url_prefix='/admin')

    from flask_login import current_user

    @app.route('/')
    def index():
        if current_user.is_authenticated:
            if current_user.role == 'admin':
                return redirect(url_for('admin.dashboard'))
            return redirect(url_for('user.dashboard'))
        return redirect(url_for('auth.login'))

    with app.app_context():
        db.create_all()
        if not User.query.filter_by(role='admin').first():
            admin = User(username='admin', email='admin@cloudvault.local', role='admin')
            admin.set_password('Admin@1234')
            db.session.add(admin)
            db.session.commit()
            print('[CloudVault] Admin created: admin / Admin@1234')

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5000, debug=False)
