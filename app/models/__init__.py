"""数据模型"""
from app.models.user import User
from app.models.department import Department
from app.models.training import Training
from app.models.enrollment import Enrollment
from app.models.approval import Approval

__all__ = ['User', 'Department', 'Training', 'Enrollment', 'Approval']