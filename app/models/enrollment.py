"""报名模型"""
from datetime import datetime
from app.extensions import db


class Enrollment(db.Model):
    """报名表"""
    __tablename__ = 'enrollments'
    
    id = db.Column(db.Integer, primary_key=True)
    training_id = db.Column(db.Integer, db.ForeignKey('trainings.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    status = db.Column(db.String(20), default='enrolled')  # enrolled, cancelled, attended
    enrolled_at = db.Column(db.DateTime, default=datetime.utcnow)
    cancelled_at = db.Column(db.DateTime)
    attended_at = db.Column(db.DateTime)
    remark = db.Column(db.Text)  # 备注
    
    # 唯一约束：同一用户不能重复报名同一培训
    __table_args__ = (
        db.UniqueConstraint('training_id', 'user_id', name='unique_enrollment'),
    )
    
    def cancel(self):
        """取消报名"""
        self.status = 'cancelled'
        self.cancelled_at = datetime.utcnow()
    
    def attend(self):
        """签到"""
        self.status = 'attended'
        self.attended_at = datetime.utcnow()
    
    def get_status_display(self):
        """获取状态显示文本"""
        status_map = {
            'enrolled': '已报名',
            'cancelled': '已取消',
            'attended': '已签到'
        }
        return status_map.get(self.status, self.status)
    
    def __repr__(self):
        return f'<Enrollment user={self.user_id} training={self.training_id}>'