"""主视图"""
from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app.models.training import Training
from app.models.enrollment import Enrollment
from app.models.user import User
from app.extensions import db
from sqlalchemy import func

main = Blueprint('main', __name__)


@main.route('/')
@login_required
def index():
    """首页"""
    # 统计数据
    total_trainings = Training.query.count()
    approved_trainings = Training.query.filter_by(status='approved').count()
    pending_trainings = Training.query.filter_by(status='pending').count()
    total_users = User.query.filter_by(is_active=True).count()
    
    # 我的报名
    my_enrollments = Enrollment.query.filter_by(
        user_id=current_user.id,
        status='enrolled'
    ).order_by(Enrollment.enrolled_at.desc()).limit(5).all()
    
    # 即将开始的培训
    from datetime import date
    upcoming_trainings = Training.query.filter(
        Training.status == 'approved',
        Training.start_date >= date.today()
    ).order_by(Training.start_date).limit(5).all()
    
    # 待审批数量（领导/管理员）
    pending_approvals = 0
    if current_user.can_approve():
        pending_approvals = Training.query.filter_by(status='pending').count()
    
    return render_template('main/index.html',
                         total_trainings=total_trainings,
                         approved_trainings=approved_trainings,
                         pending_trainings=pending_trainings,
                         total_users=total_users,
                         my_enrollments=my_enrollments,
                         upcoming_trainings=upcoming_trainings,
                         pending_approvals=pending_approvals)


@main.route('/profile')
@login_required
def profile():
    """个人中心"""
    # 我的培训统计
    my_enrollments = Enrollment.query.filter_by(user_id=current_user.id).all()
    enrolled_count = len([e for e in my_enrollments if e.status == 'enrolled'])
    attended_count = len([e for e in my_enrollments if e.status == 'attended'])
    
    # 最近报名
    recent_enrollments = Enrollment.query.filter_by(user_id=current_user.id).order_by(Enrollment.enrolled_at.desc()).limit(5).all()
    
    return render_template('main/profile.html',
                         enrolled_count=enrolled_count,
                         attended_count=attended_count,
                         recent_enrollments=recent_enrollments)
