"""报表视图"""
from datetime import datetime, date, timedelta
from flask import Blueprint, render_template, request, make_response
from flask_login import login_required, current_user
from sqlalchemy import func
from app.models.training import Training
from app.models.enrollment import Enrollment
from app.models.user import User
from app.extensions import db
import io

report = Blueprint('report', __name__)


@report.route('/')
@login_required
def index():
    """报表首页"""
    # 获取日期范围
    start_date = request.args.get('start_date', '')
    end_date = request.args.get('end_date', '')
    
    if not start_date:
        start_date = (date.today() - timedelta(days=30)).strftime('%Y-%m-%d')
    if not end_date:
        end_date = date.today().strftime('%Y-%m-%d')
    
    # 培训统计
    training_stats = get_training_stats(start_date, end_date)
    
    # 报名统计
    enrollment_stats = get_enrollment_stats(start_date, end_date)
    
    # 部门统计
    department_stats = get_department_stats()
    
    return render_template('report/index.html',
                         start_date=start_date,
                         end_date=end_date,
                         training_stats=training_stats,
                         enrollment_stats=enrollment_stats,
                         department_stats=department_stats)


def get_training_stats(start_date, end_date):
    """获取培训统计"""
    start = datetime.strptime(start_date, '%Y-%m-%d').date()
    end = datetime.strptime(end_date, '%Y-%m-%d').date()
    
    # 按状态统计
    status_stats = db.session.query(
        Training.status,
        func.count(Training.id).label('count')
    ).filter(
        Training.created_at >= start,
        Training.created_at <= end
    ).group_by(Training.status).all()
    
    # 按类型统计
    type_stats = db.session.query(
        Training.training_type,
        func.count(Training.id).label('count')
    ).filter(
        Training.created_at >= start,
        Training.created_at <= end
    ).group_by(Training.training_type).all()
    
    # 按分类统计
    category_stats = db.session.query(
        Training.category,
        func.count(Training.id).label('count')
    ).filter(
        Training.created_at >= start,
        Training.created_at <= end
    ).group_by(Training.category).all()
    
    return {
        'status': dict(status_stats),
        'type': dict(type_stats),
        'category': dict(category_stats),
        'total': sum(s[1] for s in status_stats)
    }


def get_enrollment_stats(start_date, end_date):
    """获取报名统计"""
    start = datetime.strptime(start_date, '%Y-%m-%d').date()
    end = datetime.strptime(end_date, '%Y-%m-%d').date()
    
    # 按状态统计
    status_stats = db.session.query(
        Enrollment.status,
        func.count(Enrollment.id).label('count')
    ).filter(
        Enrollment.enrolled_at >= start,
        Enrollment.enrolled_at <= end
    ).group_by(Enrollment.status).all()
    
    return {
        'status': dict(status_stats),
        'total': sum(s[1] for s in status_stats)
    }


def get_department_stats():
    """获取部门统计"""
    # 各部门报名人数
    stats = db.session.query(
        User.department,
        func.count(Enrollment.id).label('count')
    ).join(Enrollment, User.id == Enrollment.user_id)\
     .filter(Enrollment.status == 'enrolled')\
     .group_by(User.department).all()
    
    return dict(stats)


@report.route('/training-list')
@login_required
def training_list():
    """培训列表报表"""
    start_date = request.args.get('start_date', '')
    end_date = request.args.get('end_date', '')
    status = request.args.get('status', '')
    
    query = Training.query
    
    if start_date:
        start = datetime.strptime(start_date, '%Y-%m-%d').date()
        query = query.filter(Training.start_date >= start)
    if end_date:
        end = datetime.strptime(end_date, '%Y-%m-%d').date()
        query = query.filter(Training.end_date <= end)
    if status:
        query = query.filter_by(status=status)
    
    trainings = query.order_by(Training.start_date.desc()).all()
    
    return render_template('report/training_list.html',
                         trainings=trainings,
                         start_date=start_date,
                         end_date=end_date,
                         status=status)


@report.route('/enrollment-list')
@login_required
def enrollment_list():
    """报名明细报表"""
    training_id = request.args.get('training_id', type=int)
    
    query = Enrollment.query.filter_by(status='enrolled')
    
    if training_id:
        query = query.filter_by(training_id=training_id)
    
    enrollments = query.order_by(Enrollment.enrolled_at.desc()).all()
    
    trainings = Training.query.filter_by(status='approved').all()
    
    return render_template('report/enrollment_list.html',
                         enrollments=enrollments,
                         trainings=trainings,
                         selected_training=training_id)


@report.route('/attendance/<int:training_id>')
@login_required
def attendance_sheet(training_id):
    """签到表"""
    training = Training.query.get_or_404(training_id)
    enrollments = training.enrollments.filter_by(status='enrolled').all()
    
    return render_template('report/attendance.html',
                         training=training,
                         enrollments=enrollments)


@report.route('/export/trainings')
@login_required
def export_trainings():
    """导出培训列表"""
    try:
        import openpyxl
        from openpyxl.styles import Font, Alignment, Border, Side
        
        trainings = Training.query.order_by(Training.start_date.desc()).all()
        
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = '培训列表'
        
        # 表头
        headers = ['序号', '培训标题', '培训类型', '培训分类', '开始日期', '结束日期', 
                  '培训地点', '讲师/机构', '状态', '报名人数', '创建时间']
        
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = Font(bold=True)
            cell.alignment = Alignment(horizontal='center')
        
        # 数据
        for row, t in enumerate(trainings, 2):
            ws.cell(row=row, column=1, value=row-1)
            ws.cell(row=row, column=2, value=t.title)
            ws.cell(row=row, column=3, value=t.get_type_display())
            ws.cell(row=row, column=4, value=t.category or '')
            ws.cell(row=row, column=5, value=str(t.start_date))
            ws.cell(row=row, column=6, value=str(t.end_date))
            ws.cell(row=row, column=7, value=t.location or '')
            ws.cell(row=row, column=8, value=t.instructor or '')
            ws.cell(row=row, column=9, value=t.get_status_display())
            ws.cell(row=row, column=10, value=t.get_enrolled_count())
            ws.cell(row=row, column=11, value=t.created_at.strftime('%Y-%m-%d %H:%M') if t.created_at else '')
        
        # 调整列宽
        for col in ws.columns:
            max_length = 0
            column = col[0].column_letter
            for cell in col:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column].width = adjusted_width
        
        # 保存到内存
        output = io.BytesIO()
        wb.save(output)
        output.seek(0)
        
        response = make_response(output.getvalue())
        response.headers['Content-Type'] = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        response.headers['Content-Disposition'] = 'attachment; filename=trainings.xlsx'
        
        return response
        
    except ImportError:
        return '需要安装 openpyxl 库才能导出 Excel 文件', 500


@report.route('/export/enrollments/<int:training_id>')
@login_required
def export_enrollments(training_id):
    """导出报名名单"""
    try:
        import openpyxl
        from openpyxl.styles import Font, Alignment
        
        training = Training.query.get_or_404(training_id)
        enrollments = training.enrollments.filter_by(status='enrolled').all()
        
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = '报名名单'
        
        # 标题
        ws.merge_cells('A1:F1')
        ws.cell(row=1, column=1, value=f'{training.title} - 报名名单')
        ws.cell(row=1, column=1).font = Font(bold=True, size=14)
        ws.cell(row=1, column=1).alignment = Alignment(horizontal='center')
        
        # 表头
        headers = ['序号', '姓名', '部门', '职位', '手机号', '报名时间']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=3, column=col, value=header)
            cell.font = Font(bold=True)
            cell.alignment = Alignment(horizontal='center')
        
        # 数据
        for row, e in enumerate(enrollments, 4):
            ws.cell(row=row, column=1, value=row-3)
            ws.cell(row=row, column=2, value=e.user.name)
            ws.cell(row=row, column=3, value=e.user.department or '')
            ws.cell(row=row, column=4, value=e.user.position or '')
            ws.cell(row=row, column=5, value=e.user.phone or '')
            ws.cell(row=row, column=6, value=e.enrolled_at.strftime('%Y-%m-%d %H:%M') if e.enrolled_at else '')
        
        # 调整列宽
        for col in ws.columns:
            max_length = 0
            column = col[0].column_letter
            for cell in col:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column].width = adjusted_width
        
        # 保存到内存
        output = io.BytesIO()
        wb.save(output)
        output.seek(0)
        
        response = make_response(output.getvalue())
        response.headers['Content-Type'] = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        response.headers['Content-Disposition'] = f'attachment; filename=enrollments_{training_id}.xlsx'
        
        return response
        
    except ImportError:
        return '需要安装 openpyxl 库才能导出 Excel 文件', 500