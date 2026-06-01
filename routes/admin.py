from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from functools import wraps
from models import db, Contract, ContractViewer, User
from datetime import datetime

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if current_user.role != 'admin':
            flash('Chỉ admin mới có quyền truy cập.', 'danger')
            return redirect(url_for('contract.dashboard'))
        return f(*args, **kwargs)
    return decorated


@admin_bp.route('/')
@login_required
@admin_required
def dashboard():
    pending  = Contract.query.filter_by(status='PENDING').all()
    approved = Contract.query.filter_by(status='APPROVED').all()
    rejected = Contract.query.filter_by(status='REJECTED').all()
    signed   = Contract.query.filter_by(status='SIGNED').all()
    return render_template('admin_dashboard.html',
        pending=pending, approved=approved,
        rejected=rejected, signed=signed)


@admin_bp.route('/approve/<int:contract_id>', methods=['POST'])
@login_required
@admin_required
def approve(contract_id):
    c = Contract.query.get_or_404(contract_id)
    if c.status != 'PENDING':
        flash('Hợp đồng không ở trạng thái chờ duyệt.', 'warning')
        return redirect(url_for('admin.dashboard'))

    tx_hash = request.form.get('tx_hash', '')

    c.status          = 'APPROVED'
    c.tx_hash_approve = tx_hash
    c.approved_at     = datetime.utcnow()
    db.session.commit()

    if not ContractViewer.query.filter_by(
        contract_id=contract_id, user_id=c.submitter_id
    ).first():
        db.session.add(ContractViewer(
            contract_id=contract_id,
            user_id=c.submitter_id
        ))
        db.session.commit()

    flash(f'Đã duyệt hợp đồng #{contract_id}.', 'success')
    return redirect(url_for('admin.dashboard'))


@admin_bp.route('/reject/<int:contract_id>', methods=['POST'])
@login_required
@admin_required
def reject(contract_id):
    c = Contract.query.get_or_404(contract_id)
    if c.status != 'PENDING':
        flash('Hợp đồng không ở trạng thái chờ duyệt.', 'warning')
        return redirect(url_for('admin.dashboard'))

    c.status = 'REJECTED'
    db.session.commit()
    flash(f'Đã từ chối hợp đồng #{contract_id}.', 'info')
    return redirect(url_for('admin.dashboard'))


@admin_bp.route('/grant-access', methods=['POST'])
@login_required
@admin_required
def grant_access():
    contract_id = request.form.get('contract_id', type=int)
    username    = request.form.get('username', '').strip()

    user = User.query.filter_by(username=username).first()
    if not user:
        flash('Không tìm thấy người dùng.', 'danger')
        return redirect(url_for('admin.dashboard'))

    if ContractViewer.query.filter_by(
        contract_id=contract_id, user_id=user.id
    ).first():
        flash('Người dùng đã có quyền xem.', 'warning')
        return redirect(url_for('admin.dashboard'))

    db.session.add(ContractViewer(
        contract_id=contract_id,
        user_id=user.id
    ))
    db.session.commit()
    flash(f'Đã cấp quyền cho {username}.', 'success')
    return redirect(url_for('admin.dashboard'))