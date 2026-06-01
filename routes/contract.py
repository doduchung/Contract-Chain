from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from models import db, Contract, ContractViewer, ContractSignature
from utils.hash_utils import hash_file
import cloudinary
from cloudinary.uploader import upload as cloudinary_upload

contract_bp = Blueprint('contract', __name__)

# 1. TRANG BẢNG ĐIỀU KHIỂN (DASHBOARD)
@contract_bp.route('/dashboard')
@login_required
def dashboard():
    # Lấy quyền của user an toàn, nếu trống tự động gán chuỗi rỗng để tránh sập web
    user_role = (current_user.role or '').strip().lower()

    if user_role == 'admin':
        return redirect(url_for('admin.dashboard'))
        
    elif user_role == 'viewer':
        # Đối với Viewer: Chỉ lấy những hợp đồng được cấp quyền trong bảng ContractViewer
        allowed_relations = ContractViewer.query.filter_by(user_id=current_user.id).all()
        contract_ids = [rel.contract_id for rel in allowed_relations]
        contracts = Contract.query.filter(Contract.id.in_(contract_ids)).all() if contract_ids else []
    else:
        # Đối với User (Người nộp): Lấy danh sách hợp đồng do chính mình tải lên
        contracts = Contract.query.filter_by(submitter_id=current_user.id).all()

    return render_template('dashboard.html', contracts=contracts)


# 2. XỬ LÝ TẢI LÊN HỢP ĐỒNG (UPLOAD) - ĐÃ FIX LỖI COOKIE TOO LARGE & LỖI ĐƠ NÚT BẤM
@contract_bp.route('/upload', methods=['POST'])
@login_required
def upload():
    user_role = (current_user.role or '').strip().lower()
    if user_role != 'user':
        flash('Bạn không có quyền thực hiện chức năng này.', 'danger')
        return redirect(url_for('contract.dashboard'))

    title = request.form.get('title', '').strip()
    file  = request.files.get('file')

    if not title or not file or file.filename == '':
        flash('Vui lòng điền đầy đủ tiêu đề và chọn file hợp đồng hợp lệ.', 'warning')
        return redirect(url_for('contract.dashboard'))

    allowed = {'pdf', 'txt', 'docx'}
    ext = file.filename.rsplit('.', 1)[-1].lower()
    if ext not in allowed:
        flash('Chỉ chấp nhận file định dạng PDF, TXT hoặc DOCX.', 'danger')
        return redirect(url_for('contract.dashboard'))

    try:
        # Đọc tạm bytes để băm mã định danh (Hash File) phục vụ on-chain
        file_bytes = file.read()
        file_hash  = hash_file(file_bytes)

        # Kiểm tra trùng lặp mã băm trong Database trước khi upload tránh lãng phí tài nguyên
        if Contract.query.filter_by(file_hash=file_hash).first():
            flash('Hợp đồng này đã được tải lên hệ thống trước đó (trùng mã hash tệp).', 'warning')
            return redirect(url_for('contract.dashboard'))

        # QUAN TRỌNG: Đưa con trỏ file về lại vị trí đầu tiên sau khi đọc bytes
        file.seek(0)

        print("-> Đang tiến hành upload luồng file trực tiếp lên Cloudinary...")
        try:
            # Truyền trực tiếp đối tượng file thay vì biến bytes thô để giải phóng cookie session Flask
            upload_result = cloudinary_upload(
                file, 
                resource_type="auto", 
                public_id=f"{file_hash[:16]}_{file.filename}"
            )
            file_url = upload_result.get('secure_url')
        except Exception as cloud_err:
            # Bẫy bắt lỗi kết nối trực tiếp đến Cloudinary (Sai key .env hoặc chặn mạng)
            print(f"\n--- [LỖI TRỰC TIẾP CLOUDINARY]: {str(cloud_err)} ---\n")
            flash('Không thể kết nối tải file lên Cloudinary! Hãy kiểm tra lại các biến CLOUDINARY trong file .env hoặc kết nối mạng.', 'danger')
            return redirect(url_for('contract.dashboard'))

        if not file_url:
            flash('Lỗi cấu hình: Cloudinary phản hồi thành công nhưng không trả về liên kết URL hợp lệ.', 'danger')
            return redirect(url_for('contract.dashboard'))

        # Lưu thông tin bản ghi hợp đồng sạch vào Database SQLite
        new_contract = Contract(
            title        = title,
            file_hash    = file_hash,
            file_url     = file_url,
            status       = 'PENDING',
            submitter_id = current_user.id
        )
        db.session.add(new_contract)
        db.session.commit()

        flash('Nộp hợp đồng lên hệ thống thành công! Vui lòng chờ Quản trị viên phê duyệt on-chain.', 'success')
        return redirect(url_for('contract.dashboard'))

    except Exception as e:
        db.session.rollback()
        print(f"\n--- [LỖI HỆ THỐNG NỘI BỘ]: {str(e)} ---\n")
        flash(f'Quá trình xử lý tệp tin thất bại do lỗi hệ thống: {str(e)}', 'danger')
        return redirect(url_for('contract.dashboard'))


# 3. TRANG XEM CHI TIẾT HỢP ĐỒNG
@contract_bp.route('/contract/<int:contract_id>')
@login_required
def view_contract(contract_id):
    c = Contract.query.get_or_404(contract_id)

    is_submitter = (c.submitter_id == current_user.id)
    is_admin     = (current_user.role and current_user.role.strip().lower() == 'admin')
    is_viewer    = ContractViewer.query.filter_by(
        contract_id=contract_id, user_id=current_user.id
    ).first() is not None

    if not (is_submitter or is_admin or is_viewer):
        flash('Bạn không có quyền truy cập xem nội dung hợp đồng này.', 'danger')
        return redirect(url_for('contract.dashboard'))

    signatures = ContractSignature.query.filter_by(contract_id=contract_id).all()
    return render_template('view_contract.html', contract=c, signatures=signatures)


# 4. API XÁC THỰC TOÀN VẸN CỦA FILE (VERIFY HASH)
@contract_bp.route('/verify/<int:contract_id>', methods=['POST'])
@login_required
def verify(contract_id):
    c    = Contract.query.get_or_404(contract_id)
    file = request.files.get('file')

    if not file:
        return jsonify({'valid': False, 'message': 'Không có file đối chiếu được tải lên.'})

    file_hash = hash_file(file.read())
    is_valid  = (file_hash == c.file_hash)

    return jsonify({
        'valid':         is_valid,
        'stored_hash':   c.file_hash,
        'uploaded_hash': file_hash,
        'message':       'Xác thực thành công: Hợp đồng hoàn toàn nguyên vẹn, hợp lệ!' if is_valid else 'Cảnh báo: Mã hash không trùng khớp! Tệp tin đã bị chỉnh sửa hoặc giả mạo.'
    })


# 5. API LƯU TRANSACTION HASH KHI NỘP ON-CHAIN
@contract_bp.route('/save-tx', methods=['POST'])
@login_required
def save_tx():
    data        = request.get_json()
    contract_id = data.get('contract_id')
    tx_hash     = data.get('tx_hash')
    chain_id    = data.get('chain_id')

    c = Contract.query.get_or_404(contract_id)
    c.tx_hash_submit = tx_hash
    c.chain_id       = chain_id
    db.session.commit()

    return jsonify({'success': True})


# 6. API LƯU CHỮ KÝ METAMASK CỦA NGƯỜI DÙNG KHI KÝ HỢP ĐỒNG
@contract_bp.route('/sign/save', methods=['POST'])
@login_required
def save_signature():
    data        = request.get_json()
    contract_id = data.get('contract_id')
    tx_hash     = data.get('tx_hash')

    c = Contract.query.get_or_404(contract_id)

    existing = ContractSignature.query.filter_by(
        contract_id=contract_id, user_id=current_user.id
    ).first()

    if not existing:
        db.session.add(ContractSignature(
            contract_id = contract_id,
            user_id     = current_user.id,
            tx_hash     = tx_hash
        ))
        c.status = 'SIGNED'
        db.session.commit()

    return jsonify({'success': True})