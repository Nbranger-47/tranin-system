"""培训模型"""
from datetime import datetime
from app.extensions import db


class Training(db.Model):
    """培训表"""
    __tablename__ = 'trainings'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    training_type = db.Column(db.String(50))  # internal, external, online
    category = db.Column(db.String(50))  # technical, management, safety, etc.
    
    # 时间信息
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    registration_deadline = db.Column(db.DateTime)  # 精确到时分
    
    # 审批人
    approver_id = db.Column(db.Integer, db.ForeignKey('users.id'))  # 指定审批人
    
    # 地点和讲师
    location = db.Column(db.String(200))
    instructor = db.Column(db.String(100))
    
    # 人数限制
    max_participants = db.Column(db.Integer, default=0)  # 0表示不限制
    
    # 申请信息
    applicant_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    status = db.Column(db.String(20), default='draft')  # draft, pending, approved, rejected, finished
    
    # 审批信息
    approved_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    approved_at = db.Column(db.DateTime)
    approval_comment = db.Column(db.Text)
    
    # 时间戳
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系
    enrollments = db.relationship('Enrollment', backref='training', lazy='dynamic',
                                  cascade='all, delete-orphan')
    approvals = db.relationship('Approval', backref='training', lazy='dynamic',
                                cascade='all, delete-orphan')
    
    def get_enrolled_count(self):
        """获取已报名人数"""
        return self.enrollments.filter_by(status='enrolled').count()
    
    def get_available_seats(self):
        """获取剩余名额"""
        if self.max_participants == 0:
            return float('inf')
        return max(0, self.max_participants - self.get_enrolled_count())
    
    def is_full(self):
        """是否已满"""
        if self.max_participants == 0:
            return False
        return self.get_enrolled_count() >= self.max_participants
    
    def can_enroll(self):
        """是否可以报名"""
        from datetime import datetime
        if self.status != 'approved':
            return False
        if self.registration_deadline and self.registration_deadline < datetime.now():
            return False
        if self.is_full():
            return False
        return True
    
    def is_user_enrolled(self, user_id):
        """检查用户是否已报名"""
        return self.enrollments.filter_by(user_id=user_id, status='enrolled').first() is not None
    
    def get_status_display(self):
        """获取状态显示文本"""
        status_map = {
            'draft': '草稿',
            'pending': '待审批',
            'approved': '已批准',
            'rejected': '已驳回',
            'finished': '已结束'
        }
        return status_map.get(self.status, self.status)
    
    def get_type_display(self):
        """获取培训类型显示文本"""
        type_map = {
            'internal': '内部培训',
            'external': '外部培训',
            'online': '在线培训'
        }
        return type_map.get(self.training_type, self.training_type or '未指定')
    
    def __repr__(self):
        return f'<Training {self.title}>'