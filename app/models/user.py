"""用户模型"""
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from app.extensions import db


class User(UserMixin, db.Model):
    """用户表"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    name = db.Column(db.String(50), nullable=False)
    department = db.Column(db.String(100))
    position = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    email = db.Column(db.String(100))
    role = db.Column(db.String(20), nullable=False, default='user')  # admin, leader, user
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    # 关系
    led_department = db.relationship('Department', foreign_keys='Department.leader_id', backref='leader_user', uselist=False)
    trainings = db.relationship('Training', foreign_keys='Training.applicant_id', backref='applicant', lazy='dynamic')
    approved_trainings = db.relationship('Training', foreign_keys='Training.approved_by', backref='approver_user', lazy='dynamic')
    enrollments = db.relationship('Enrollment', foreign_keys='Enrollment.user_id', backref='user', lazy='dynamic')
    approvals = db.relationship('Approval', foreign_keys='Approval.approver_id', backref='approver', lazy='dynamic')
    
    def set_password(self, password):
        """设置密码"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """验证密码"""
        return check_password_hash(self.password_hash, password)
    
    def is_admin(self):
        """是否是管理员"""
        return self.role == 'admin'
    
    def is_leader(self):
        """是否是领导"""
        return self.role == 'leader'
    
    def can_approve(self):
        """是否有审批权限"""
        return self.role in ['admin', 'leader']
    
    def get_enrolled_trainings(self):
        """获取已报名的培训"""
        return [e.training for e in self.enrollments.filter_by(status='enrolled').all()]
    
    def get_pending_approvals(self):
        """获取待审批的培训（领导/管理员）"""
        if not self.can_approve():
            return []
        from app.models.training import Training
        return Training.query.filter_by(status='pending').all()
    
    def __repr__(self):
        return f'<User {self.username}>'