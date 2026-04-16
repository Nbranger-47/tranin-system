"""部门模型"""
from datetime import datetime
from app.extensions import db


class Department(db.Model):
    """部门表"""
    __tablename__ = 'departments'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    leader_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 关系
    members = db.relationship('User', foreign_keys='User.department', 
                              primaryjoin='User.department==Department.name',
                              backref='department_obj', lazy='dynamic')
    
    def get_member_count(self):
        """获取部门成员数量"""
        return User.query.filter_by(department=self.name).count()
    
    def __repr__(self):
        return f'<Department {self.name}>'


from app.models.user import User