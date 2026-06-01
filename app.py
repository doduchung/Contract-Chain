import os
from flask import Flask, redirect, url_for
from flask_login import LoginManager, current_user
from dotenv import load_dotenv
from models import db, User
import cloudinary

# 1. Tải các biến môi trường từ file .env
load_dotenv()

app = Flask(__name__)

# 2. Cấu hình hệ thống đồng bộ 100% với file .env của bạn
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'baimat_blockchain_contract_123')

# Đọc biến DATABASE_URL từ file .env, nếu không có mặc định tạo file contracts.db tại thư mục gốc
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///contracts.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # Giới hạn file tối đa 16MB

# 3. Cấu hình Cloudinary động đọc trực tiếp từ file .env một cách bảo mật
cloudinary.config(
    cloud_name = os.getenv('CLOUDINARY_CLOUD_NAME'),
    api_key    = os.getenv('CLOUDINARY_API_KEY'),
    api_secret = os.getenv('CLOUDINARY_API_SECRET'),
    secure     = True
)

# 4. Khởi tạo Cơ sở dữ liệu và Quản lý đăng nhập với Flask-Login
db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = 'auth.login'
login_manager.login_message_category = 'warning'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Điều hướng trang chủ thông minh: Đã đăng nhập thì vào thẳng /dashboard, chưa thì về /auth/login
@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('contract.dashboard'))
    return redirect(url_for('auth.login'))

# 5. Đăng ký các Blueprints kèm theo tiền tố URL rõ ràng
from routes.auth     import auth_bp
from routes.contract import contract_bp
from routes.admin    import admin_bp

app.register_blueprint(auth_bp, url_prefix='/auth')
app.register_blueprint(contract_bp)
app.register_blueprint(admin_bp, url_prefix='/admin')

# 6. Khởi chạy Server và tự động tạo file Database đồng bộ
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        print("-> Cơ sở dữ liệu đã được đồng bộ và khởi tạo thành công theo file .env!")
        
    app.run(debug=True)