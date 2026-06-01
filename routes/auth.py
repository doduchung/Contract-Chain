from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from models import db, User
from werkzeug.security import generate_password_hash, check_password_hash

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        role     = request.form.get('role', 'user').strip()

        if not username or not password:
            flash('Vui lòng điền đầy đủ tên đăng nhập và mật khẩu.', 'danger')
            return redirect(url_for('auth.register'))

        if User.query.filter_by(username=username).first():
            flash('Tên đăng nhập đã tồn tại. Vui lòng chọn tên khác.', 'danger')
            return redirect(url_for('auth.register'))

        # Khởi tạo User chuẩn theo file models.py của bạn (Không chứa cột email)
        new_user = User(
            username = username,
            password = generate_password_hash(password),
            role     = role
        )
        
        try:
            db.session.add(new_user)
            db.session.commit()
            flash('Đăng ký tài khoản thành công! Hãy đăng nhập.', 'success')
            return redirect(url_for('auth.login'))
        except Exception as e:
            db.session.rollback()
            flash(f'Lỗi hệ thống database: {str(e)}', 'danger')
            return redirect(url_for('auth.register'))

    return render_template('register.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        user = User.query.filter_by(username=username).first()
        
        if not user or not check_password_hash(user.password, password):
            flash('Sai tên đăng nhập hoặc mật khẩu.', 'danger')
            return redirect(url_for('auth.login'))

        # Tiến hành ghi nhận Session đăng nhập qua Flask-Login
        login_user(user, remember=True)
        flash(f'Xin chào {user.username}!', 'success')

        # Kiểm tra vai trò hệ thống và bẻ hướng chính xác
        user_role = (user.role or '').strip().lower()

        if user_role == 'admin':
            return redirect(url_for('admin.dashboard'))
            
        return redirect(url_for('contract.dashboard'))

    return render_template('login.html')


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Bạn đã đăng xuất thành công.', 'info')
    return redirect(url_for('auth.login'))


# ĐƯỜNG DẪN TỐI CAO: Xử lý dứt điểm lỗi kẹt Session cứng trên trình duyệt Chrome của bạn
@auth_bp.route('/clear-session')
def clear_session():
    from flask import session, make_response
    session.clear()
    logout_user()
    
    response = make_response(redirect(url_for('auth.login')))
    response.set_cookie('session', '', expires=0)
    
    flash('Hệ thống cache và session lỗi đã được làm sạch! Bạn có thể đăng nhập bình thường.', 'success')
    return response