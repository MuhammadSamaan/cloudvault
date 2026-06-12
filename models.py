import os
from datetime import datetime
from extensions import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(16), nullable=False, default='user')
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    avatar = db.Column(db.String(255), default=None)
    files = db.relationship('File', backref='owner', lazy='dynamic', cascade='all, delete-orphan')
    logs = db.relationship('Log', backref='user', lazy='dynamic', cascade='all, delete-orphan')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def total_storage_bytes(self):
        return sum(f.size_bytes for f in self.files if not f.is_deleted)

    def file_count(self):
        return self.files.filter_by(is_deleted=False).count()

class File(db.Model):
    __tablename__ = 'files'
    id = db.Column(db.Integer, primary_key=True)
    original_name = db.Column(db.String(255), nullable=False)
    stored_name = db.Column(db.String(255), nullable=False, unique=True)
    category = db.Column(db.String(64), default='General')
    size_bytes = db.Column(db.Integer, default=0)
    mime_type = db.Column(db.String(128))
    is_deleted = db.Column(db.Boolean, default=False)
    is_shared = db.Column(db.Boolean, default=False)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    shares = db.relationship('Share', backref='file', lazy='dynamic', cascade='all, delete-orphan')

    def size_human(self):
        return _human_size(self.size_bytes)

    def extension(self):
        return os.path.splitext(self.original_name)[1].lstrip('.').lower()

    def icon(self):
        ext = self.extension()
        icons = {
            'pdf':'📄','doc':'📝','docx':'📝','txt':'📃',
            'xls':'📊','xlsx':'📊','csv':'📊',
            'png':'🖼','jpg':'🖼','jpeg':'🖼',
            'mp4':'🎬','mp3':'🎵','zip':'🗜','rar':'🗜',
        }
        return icons.get(ext, '📁')

class Share(db.Model):
    __tablename__ = 'shares'
    id = db.Column(db.Integer, primary_key=True)
    file_id = db.Column(db.Integer, db.ForeignKey('files.id'), nullable=False)
    shared_with_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    shared_at = db.Column(db.DateTime, default=datetime.utcnow)
    shared_with = db.relationship('User', foreign_keys=[shared_with_id])

class Log(db.Model):
    __tablename__ = 'logs'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    action = db.Column(db.String(64), nullable=False)
    detail = db.Column(db.String(255))
    ip_address = db.Column(db.String(45))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

def _human_size(n):
    for unit in ('B','KB','MB','GB'):
        if n < 1024:
            return f'{n:.1f} {unit}'
        n /= 1024
    return f'{n:.1f} TB'
