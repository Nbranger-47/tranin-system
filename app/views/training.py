"""培训视图"""
from datetime import date, datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from app.forms.training import TrainingForm
from app.models.training import Training
from app.models.user import User
from app.models.department import Department
from app.extensions import db
from config import Config

training = Blueprint('training', __name__)


def get_available_approvers():
    """获取可用的审批人列表（用户所在部门的领导）"""
    approvers = []
    
    if current_user.department:
        # 查找用户所在部门的领导
        dept = Department.query.filter_by(name=current_user.department).first()
        if dept and dept.leader_id:
            leader = User.query.get(dept.leader_id)
            if leader and leader.is_active:
                approvers.append((leader.id, f'{leader.name} ({leader.department} - 部门领导)'))
        
        # 如果部门没有领导，查找该部门所有领导角色的用户
        if not approvers:
            leaders = User.query.filter_by(department=current_user.department, role='leader', is_active=True).all()
            for leader in leaders:
                approvers.append((leader.id, f'{leader.name} ({leader.department} - 领导)'))
    
    # 如果没有部门领导，添加所有管理员
    if not approvers:
        admins = User.query.filter_by(role='admin', is_active=True).all()
        for admin in admins:
            approvers.append((admin.id, f'{admin.name} (管理员)'))
    
    return approvers


@training.route('/')
@login_required
def list():
    """培训列表"""
    page = request.args.get('page', 1, type=int)
    status = request.args.get('status', '')
    keyword = request.args.get('keyword', '')
    
    query = Training.query
    
    if status:
        query = query.filter_by(status=status)
    
    if keyword:
        query = query.filter(Training.title.contains(keyword))
    
    trainings = query.order_by(Training.created_at.desc()).paginate(
        page=page, per_page=Config.ITEMS_PER_PAGE, error_out=False
    )
    
    return render_template('training/list.html', 
                         trainings=trainings, 
                         status=status, 
                         keyword=keyword)


@training.route('/<int:id>')
@login_required
def detail(id):
    """培训详情"""
    training = Training.query.get_or_404(id)
    
    # 检查当前用户是否已报名
    is_enrolled = training.is_user_enrolled(current_user.id)
    can_enroll = training.can_enroll()
    
    # 获取报名列表（管理员和申请人可见）
    enrollments = None
    if current_user.is_admin() or current_user.id == training.applicant_id:
        enrollments = training.enrollments.filter_by(status='enrolled').all()
    
    return render_template('training/detail.html',
                         training=training,
                         is_enrolled=is_enrolled,
                         can_enroll=can_enroll,
                         enrollments=enrollments)


@training.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    """创建培训申请"""
    form = TrainingForm()
    
    # 设置审批人下拉选项
    approvers = get_available_approvers()
    form.approver_id.choices = [(0, '-- 请选择审批人 --')] + approvers
    
    if not approvers:
        flash('您的部门暂无领导，请联系管理员设置部门领导', 'warning')
    
    if form.validate_on_submit():
        approver_id = form.approver_id.data if form.approver_id.data and form.approver_id.data > 0 else None
        training = Training(
            title=form.title.data,
            description=form.description.data,
            training_type=form.training_type.data,
            category=form.category.data,
            start_date=form.start_date.data,
            end_date=form.end_date.data,
            registration_deadline=form.registration_deadline.data,
            location=form.location.data,
            instructor=form.instructor.data,
            max_participants=form.max_participants.data or 99,
            applicant_id=current_user.id,
            approver_id=approver_id,
            status='draft'
        )
        db.session.add(training)
        db.session.commit()
        flash('培训申请已创建', 'success')
        return redirect(url_for('training.detail', id=training.id))
    
    return render_template('training/form.html', form=form, title='创建培训申请')


@training.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    """编辑培训"""
    training = Training.query.get_or_404(id)
    
    # 只有申请人且状态为草稿或已驳回时才能编辑
    if training.applicant_id != current_user.id:
        abort(403)
    if training.status not in ['draft', 'rejected']:
        flash('该培训申请不能编辑', 'warning')
        return redirect(url_for('training.detail', id=id))
    
    form = TrainingForm()
    
    # 设置审批人下拉选项
    approvers = get_available_approvers()
    form.approver_id.choices = [(0, '-- 请选择审批人 --')] + approvers
    
    if form.validate_on_submit():
        training.title = form.title.data
        training.description = form.description.data
        training.training_type = form.training_type.data
        training.category = form.category.data
        training.start_date = form.start_date.data
        training.end_date = form.end_date.data
        training.registration_deadline = form.registration_deadline.data
        training.location = form.location.data
        training.instructor = form.instructor.data
        training.max_participants = form.max_participants.data or 99
        training.approver_id = form.approver_id.data if form.approver_id.data and form.approver_id.data > 0 else None
        db.session.commit()
        flash('培训申请已更新', 'success')
        return redirect(url_for('training.detail', id=training.id))
    
    # 填充表单
    form.title.data = training.title
    form.description.data = training.description
    form.training_type.data = training.training_type
    form.category.data = training.category
    form.start_date.data = training.start_date
    form.end_date.data = training.end_date
    form.registration_deadline.data = training.registration_deadline
    form.location.data = training.location
    form.instructor.data = training.instructor
    form.max_participants.data = training.max_participants
    form.approver_id.data = training.approver_id or 0
    
    return render_template('training/form.html', form=form, title='编辑培训申请', training=training)


@training.route('/<int:id>/submit')
@login_required
def submit(id):
    """提交审批"""
    training = Training.query.get_or_404(id)
    
    if training.applicant_id != current_user.id:
        abort(403)
    if training.status != 'draft':
        flash('只有草稿状态的培训申请才能提交审批', 'warning')
        return redirect(url_for('training.detail', id=id))
    
    if not training.approver_id:
        flash('请先选择审批人', 'warning')
        return redirect(url_for('training.edit', id=id))
    
    training.status = 'pending'
    db.session.commit()
    flash('培训申请已提交审批', 'success')
    return redirect(url_for('training.detail', id=id))


@training.route('/<int:id>/delete')
@login_required
def delete(id):
    """删除培训"""
    training = Training.query.get_or_404(id)
    
    # 只有申请人且状态为草稿时才能删除
    if training.applicant_id != current_user.id and not current_user.is_admin():
        abort(403)
    if training.status not in ['draft', 'rejected']:
        flash('该培训申请不能删除', 'warning')
        return redirect(url_for('training.detail', id=id))
    
    db.session.delete(training)
    db.session.commit()
    flash('培训申请已删除', 'success')
    return redirect(url_for('training.list'))


@training.route('/my')
@login_required
def my_trainings():
    """我的培训申请"""
    page = request.args.get('page', 1, type=int)
    trainings = Training.query.filter_by(applicant_id=current_user.id)\
        .order_by(Training.created_at.desc())\
        .paginate(page=page, per_page=Config.ITEMS_PER_PAGE, error_out=False)
    
    return render_template('training/my.html', trainings=trainings)