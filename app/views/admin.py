"""管理视图"""
from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from app.forms.user import UserForm
from app.forms.auth import RegistrationForm
from app.models.user import User
from app.models.department import Department
from app.models.training import Training
from app.models.enrollment import Enrollment
from app.extensions import db
from config import Config

admin = Blueprint('admin', __name__)


def admin_required(func):
    """管理员权限装饰器"""
    def wrapper(*args, **kwargs):
        if not current_user.is_admin():
            abort(403)
        return func(*args, **kwargs)
    wrapper.__name__ = func.__name__
    return wrapper


@admin.route('/')
@login_required
@admin_required
def index():
    """管理首页"""
    # 统计数据
    total_users = User.query.count()
    total_trainings = Training.query.count()
    total_enrollments = Enrollment.query.count()
    
    return render_template('admin/index.html',
                         total_users=total_users,
                         total_trainings=total_trainings,
                         total_enrollments=total_enrollments)


# ==================== 用户管理 ====================

@admin.route('/users')
@login_required
@admin_required
def users():
    """用户列表"""
    page = request.args.get('page', 1, type=int)
    keyword = request.args.get('keyword', '')
    role = request.args.get('role', '')
    
    query = User.query
    
    if keyword:
        query = query.filter(
            (User.name.contains(keyword)) | 
            (User.username.contains(keyword)) |
            (User.department.contains(keyword))
        )
    
    if role:
        query = query.filter_by(role=role)
    
    users = query.order_by(User.created_at.desc()).paginate(
        page=page, per_page=Config.ITEMS_PER_PAGE, error_out=False
    )
    
    return render_template('admin/users.html', users=users, keyword=keyword, role=role)


@admin.route('/users/create', methods=['GET', 'POST'])
@login_required
@admin_required
def create_user():
    """创建用户"""
    form = UserForm()
    
    # 获取所有部门用于下拉选择
    departments = Department.query.order_by(Department.name).all()
    form.department.choices = [('', '-- 请选择部门 --')] + [(d.name, d.name) for d in departments]
    
    if form.validate_on_submit():
        user = User(
            username=form.username.data,
            name=form.name.data,
            department=form.department.data if form.department.data else None,
            position=form.position.data,
            phone=form.phone.data,
            email=form.email.data,
            role=form.role.data,
            is_active=form.is_active.data == 'True'
        )
        if form.password.data:
            user.set_password(form.password.data)
        else:
            user.set_password('123456')  # 默认密码
        db.session.add(user)
        db.session.commit()
        flash('用户创建成功', 'success')
        return redirect(url_for('admin.users'))
    
    return render_template('admin/user_form.html', form=form, title='创建用户')


@admin.route('/users/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_user(id):
    """编辑用户"""
    user = User.query.get_or_404(id)
    form = UserForm(original_username=user.username)
    
    # 获取所有部门用于下拉选择
    departments = Department.query.order_by(Department.name).all()
    form.department.choices = [('', '-- 请选择部门 --')] + [(d.name, d.name) for d in departments]
    
    if form.validate_on_submit():
        user.username = form.username.data
        user.name = form.name.data
        user.department = form.department.data if form.department.data else None
        user.position = form.position.data
        user.phone = form.phone.data
        user.email = form.email.data
        user.role = form.role.data
        user.is_active = form.is_active.data == 'True'
        
        if form.password.data:
            user.set_password(form.password.data)
        
        db.session.commit()
        flash('用户信息已更新', 'success')
        return redirect(url_for('admin.users'))
    
    # 填充表单
    form.username.data = user.username
    form.name.data = user.name
    form.department.data = user.department
    form.position.data = user.position
    form.phone.data = user.phone
    form.email.data = user.email
    form.role.data = user.role
    form.is_active.data = str(user.is_active)
    
    return render_template('admin/user_form.html', form=form, title='编辑用户', user=user)


@admin.route('/users/<int:id>/delete')
@login_required
@admin_required
def delete_user(id):
    """删除用户"""
    user = User.query.get_or_404(id)
    
    if user.id == current_user.id:
        flash('不能删除自己的账号', 'danger')
        return redirect(url_for('admin.users'))
    
    db.session.delete(user)
    db.session.commit()
    flash('用户已删除', 'success')
    return redirect(url_for('admin.users'))


@admin.route('/users/<int:id>/reset-password')
@login_required
@admin_required
def reset_user_password(id):
    """重置用户密码"""
    user = User.query.get_or_404(id)
    user.set_password('123456')
    db.session.commit()
    flash(f'用户 {user.name} 的密码已重置为 123456', 'success')
    return redirect(url_for('admin.users'))


# ==================== 部门管理 ====================

@admin.route('/departments')
@login_required
@admin_required
def departments():
    """部门列表"""
    departments = Department.query.order_by(Department.name).all()
    return render_template('admin/departments.html', departments=departments)


@admin.route('/departments/create', methods=['GET', 'POST'])
@login_required
@admin_required
def create_department():
    """创建部门"""
    from flask_wtf import FlaskForm
    from wtforms import StringField, TextAreaField, SelectField, SubmitField
    from wtforms.validators import DataRequired, Length, Optional
    
    # 获取所有用户用于下拉选择
    users = User.query.filter_by(is_active=True).order_by(User.name).all()
    user_choices = [(0, '-- 请选择部门负责人 --')] + [(u.id, f'{u.name} ({u.username})') for u in users]
    
    class DepartmentForm(FlaskForm):
        name = StringField('部门名称', validators=[DataRequired(), Length(1, 100)])
        description = TextAreaField('部门描述', validators=[Optional(), Length(0, 500)])
        leader_id = SelectField('部门负责人', choices=user_choices, coerce=int, validators=[Optional()])
        submit = SubmitField('创建')
    
    form = DepartmentForm()
    if form.validate_on_submit():
        leader_id = form.leader_id.data if form.leader_id.data and form.leader_id.data > 0 else None
        dept = Department(
            name=form.name.data,
            description=form.description.data,
            leader_id=leader_id
        )
        db.session.add(dept)
        db.session.commit()
        flash('部门创建成功', 'success')
        return redirect(url_for('admin.departments'))
    
    return render_template('admin/department_form.html', form=form, title='创建部门')


@admin.route('/departments/<int:id>/delete')
@login_required
@admin_required
def delete_department(id):
    """删除部门"""
    dept = Department.query.get_or_404(id)
    db.session.delete(dept)
    db.session.commit()
    flash('部门已删除', 'success')
    return redirect(url_for('admin.departments'))


# ==================== 培训管理 ====================

@admin.route('/trainings')
@login_required
@admin_required
def trainings():
    """培训管理列表"""
    page = request.args.get('page', 1, type=int)
    status = request.args.get('status', '')
    
    query = Training.query
    
    if status:
        query = query.filter_by(status=status)
    
    trainings = query.order_by(Training.created_at.desc()).paginate(
        page=page, per_page=Config.ITEMS_PER_PAGE, error_out=False
    )
    
    return render_template('admin/trainings.html', trainings=trainings, status=status)


@admin.route('/trainings/<int:id>/finish')
@login_required
@admin_required
def finish_training(id):
    """结束培训"""
    training = Training.query.get_or_404(id)
    training.status = 'finished'
    db.session.commit()
    flash('培训已结束', 'success')
    return redirect(url_for('admin.trainings'))


# ==================== 报名管理 ====================

@admin.route('/enrollments')
@login_required
@admin_required
def enrollments():
    """报名明细"""
    page = request.args.get('page', 1, type=int)
    keyword = request.args.get('keyword', '')
    status = request.args.get('status', '')
    
    query = Enrollment.query.join(Training, Enrollment.training_id == Training.id).join(User, Enrollment.user_id == User.id)
    
    if keyword:
        query = query.filter(
            (Training.title.contains(keyword)) | 
            (User.name.contains(keyword))
        )
    
    if status:
        query = query.filter(Enrollment.status == status)
    
    enrollments = query.order_by(Enrollment.enrolled_at.desc()).paginate(
        page=page, per_page=Config.ITEMS_PER_PAGE, error_out=False
    )
    
    return render_template('admin/enrollments.html', enrollments=enrollments, keyword=keyword, status=status)
