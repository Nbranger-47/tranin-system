"""报名视图"""
from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from app.forms.enrollment import EnrollmentForm
from app.models.training import Training
from app.models.enrollment import Enrollment
from app.extensions import db

enrollment = Blueprint('enrollment', __name__)


@enrollment.route('/')
@login_required
def my():
    """我的报名"""
    from datetime import date
    
    page = request.args.get('page', 1, type=int)
    status = request.args.get('status', '')
    
    query = Enrollment.query.filter_by(user_id=current_user.id)
    
    if status:
        query = query.filter_by(status=status)
    
    enrollments = query.order_by(Enrollment.enrolled_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    
    return render_template('enrollment/my.html', enrollments=enrollments, status=status, today=date.today())


@enrollment.route('/training/<int:training_id>', methods=['GET', 'POST'])
@login_required
def create(training_id):
    """报名培训"""
    training = Training.query.get_or_404(training_id)
    
    # 检查是否可以报名
    if not training.can_enroll():
        flash('该培训暂不可报名', 'warning')
        return redirect(url_for('training.detail', id=training_id))
    
    # 检查是否已报名
    if training.is_user_enrolled(current_user.id):
        flash('您已报名该培训', 'info')
        return redirect(url_for('training.detail', id=training_id))
    
    form = EnrollmentForm()
    if form.validate_on_submit():
        enrollment = Enrollment(
            training_id=training_id,
            user_id=current_user.id,
            remark=form.remark.data
        )
        db.session.add(enrollment)
        db.session.commit()
        flash('报名成功！', 'success')
        return redirect(url_for('training.detail', id=training_id))
    
    return render_template('enrollment/form.html', form=form, training=training)


@enrollment.route('/<int:id>/cancel')
@login_required
def cancel(id):
    """取消报名"""
    enrollment = Enrollment.query.get_or_404(id)
    
    # 只能取消自己的报名
    if enrollment.user_id != current_user.id:
        abort(403)
    
    # 只能取消已报名状态的
    if enrollment.status != 'enrolled':
        flash('该报名不能取消', 'warning')
        return redirect(url_for('enrollment.my'))
    
    # 检查培训是否已开始
    from datetime import date
    if enrollment.training.start_date <= date.today():
        flash('培训已开始，无法取消报名', 'warning')
        return redirect(url_for('enrollment.my'))
    
    enrollment.cancel()
    db.session.commit()
    flash('已取消报名', 'success')
    return redirect(url_for('enrollment.my'))


@enrollment.route('/training/<int:training_id>/participants')
@login_required
def participants(training_id):
    """查看培训报名人员"""
    training = Training.query.get_or_404(training_id)
    
    # 只有管理员、领导和申请人可以查看
    if not (current_user.is_admin() or current_user.is_leader() or 
            current_user.id == training.applicant_id):
        abort(403)
    
    enrollments = training.enrollments.filter_by(status='enrolled').all()
    
    return render_template('enrollment/participants.html', 
                         training=training, 
                         enrollments=enrollments)


@enrollment.route('/<int:id>/attend')
@login_required
def attend(id):
    """签到"""
    enrollment = Enrollment.query.get_or_404(id)
    
    # 只有管理员可以签到
    if not current_user.is_admin():
        abort(403)
    
    enrollment.attend()
    db.session.commit()
    flash('签到成功', 'success')
    return redirect(url_for('enrollment.participants', training_id=enrollment.training_id))