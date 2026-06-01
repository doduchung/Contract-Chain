from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    id           = db.Column(db.Integer, primary_key=True)
    username     = db.Column(db.String(80),  unique=True, nullable=False)
    password     = db.Column(db.String(256), nullable=False)
    role         = db.Column(db.String(20),  default='user')  # 'user', 'admin', 'viewer'
    wallet       = db.Column(db.String(42))   # địa chỉ ví MetaMask
    created_at   = db.Column(db.DateTime, default=datetime.utcnow)

class Contract(db.Model):
    id              = db.Column(db.Integer, primary_key=True)
    chain_id        = db.Column(db.Integer)           # ID của hợp đồng trên blockchain
    title           = db.Column(db.String(200), nullable=False)
    file_hash       = db.Column(db.String(64),  nullable=False, unique=True)
    file_url        = db.Column(db.String(500), nullable=False)
    status          = db.Column(db.String(20),  default='PENDING') # PENDING, APPROVED, REJECTED
    submitter_id    = db.Column(db.Integer, db.ForeignKey('user.id'))
    tx_hash_submit  = db.Column(db.String(66))   # transaction hash khi nộp
    tx_hash_approve = db.Column(db.String(66))   # transaction hash khi duyệt
    created_at      = db.Column(db.DateTime, default=datetime.utcnow)
    approved_at     = db.Column(db.DateTime)

    # Thiết lập mối quan hệ để gọi nhanh: contract.submitter.username
    submitter = db.relationship('User', backref='contracts')

class ContractViewer(db.Model):
    id          = db.Column(db.Integer, primary_key=True)
    contract_id = db.Column(db.Integer, db.ForeignKey('contract.id'))
    user_id     = db.Column(db.Integer, db.ForeignKey('user.id'))

    # Thiết lập mối quan hệ để gọi thông tin người xem được cấp quyền
    contract = db.relationship('Contract', backref='viewers')
    user     = db.relationship('User', backref='viewable_contracts')

class ContractSignature(db.Model):
    id          = db.Column(db.Integer, primary_key=True)
    contract_id = db.Column(db.Integer, db.ForeignKey('contract.id'))
    user_id     = db.Column(db.Integer, db.ForeignKey('user.id'))
    tx_hash     = db.Column(db.String(66))       # transaction hash khi người dùng ký bằng MetaMask
    signed_at   = db.Column(db.DateTime, default=datetime.utcnow)

    # Thiết lập mối quan hệ để hiển thị danh sách chữ ký trong trang chi tiết hợp đồng
    contract = db.relationship('Contract', backref='signatures')
    user     = db.relationship('User', backref='signed_contracts')