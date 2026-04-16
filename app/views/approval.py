"""审批视图"""
from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from app.forms.approval import ApprovalForm
from app.models.training import Training
from app.models.approval import Approval
from app.extensions import db
from config import Config

approval = Blueprint('approval', __name__)


@approval.route('/')
@login_required
def list():
    """待审批列表"""
    if not current_user.can_approve():
        flash('您没有审批权限', 'warning')
        return redirect(url_for('main.index'))
    
    page = request.args.get('page', 1, type=int)
    
    # 只显示指定给当前用户的待审批培训
    # 管理员可以看到所有待审批的培训
    if current_user.is_admin():
        trainings = Training.query.filter_by(status='pending')\
            .order_by(Training.created_at.desc())\
            .paginate(page=page, per_page=Config.ITEMS_PER_PAGE, error_out=False)
    else:
        # 领导只能看到指定给自己的待审批培训
        trainings = Training.query.filter_by(status='pending', approver_id=current_user.id)\
            .order_by(Training.created_at.desc())\
            .paginate(page=page, per_page=Config.ITEMS_PER_PAGE, error_out=False)
    
    return render_template('approval/list.html', trainings=trainings)


@approval.route('/training/<int:training_id>', methods=['GET', 'POST'])
@login_required
def approve(training_id):
    """审批培训"""
    if not current_user.can_approve():
        flash('您没有审批权限', 'warning')
        return redirect(url_for('main.index'))
    
    training = Training.query.get_or_404(training_id)
    
    # 检查是否有权限审批该培训
    if not current_user.is_admin() and training.approver_id != current_user.id:
        flash('您没有权限审批该培训', 'warning')
        return redirect(url_for('approval.list'))
    
    if training.status != 'pending':
        flash('该培训申请不在待审批状态', 'warning')
        return redirect(url_for('approval.list'))
    
    form = ApprovalForm()
    if form.validate_on_submit():
        # 创建审批记录
        approval = Approval(
            training_id=training_id,
            approver_id=current_user.id,
            status=form.status.data,
            comment=form.comment.data
        )
        db.session.add(approval)
        
        # 更新培训状态
        training.status = form.status.data
        training.approved_by = current_user.id
        training.approved_at = datetime.utcnow()
        training.approval_comment = form.comment.data
        
        db.session.commit()
        
        if form.status.data == 'approved':
            flash('培训申请已批准', 'success')
        else:
            flash('培训申请已驳回', 'warning')
        
        return redirect(url_for('approval.list'))
    
    return render_template('approval/form.html', form=form, training=training)


@approval.route('/history')
@login_required
def history():
    """审批历史"""
    if not current_user.can_approve():
        flash('您没有审批权限', 'warning')
        return redirect(url_for('main.index'))
    
    page = request.args.get('page', 1, type=int)
    approvals = Approval.query.filter_by(approver_id=current_user.id)\
        .order_by(Approval.created_at.desc())\
        .paginate(page=page, per_page=Config.ITEMS_PER_PAGE, error_out=False)
    
    return render_template('approval/history.html', approvals=approvals)