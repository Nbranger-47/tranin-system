"""审批模型"""
from datetime import datetime
from app.extensions import db


class Approval(db.Model):
    """审批表"""
    __tablename__ = 'approvals'
    
    id = db.Column(db.Integer, primary_key=True)
    training_id = db.Column(db.Integer, db.ForeignKey('trainings.id'), nullable=False)
    approver_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    status = db.Column(db.String(20), nullable=False)  # approved, rejected
    comment = db.Column(db.Text)  # 审批意见
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def get_status_display(self):
        """获取状态显示文本"""
        status_map = {
            'approved': '已通过',
            'rejected': '已驳回'
        }
        return status_map.get(self.status, self.status)
    
    def __repr__(self):
        return f'<Approval training={self.training_id} status={self.status}>'