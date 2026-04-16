"""培训表单"""
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, IntegerField, DateField, SelectField, SubmitField, DateTimeLocalField
from wtforms.validators import DataRequired, Length, Optional, NumberRange


class TrainingForm(FlaskForm):
    """培训申请表单"""
    title = StringField('培训标题', validators=[
        DataRequired(message='请输入培训标题'),
        Length(1, 200, message='标题长度应在1-200个字符之间')
    ])
    description = TextAreaField('培训内容描述', validators=[
        Optional(),
        Length(0, 2000, message='描述长度不能超过2000个字符')
    ])
    training_type = SelectField('培训类型', choices=[
        ('', '-- 请选择 --'),
        ('internal', '内部培训'),
        ('external', '外部培训'),
        ('online', '在线培训')
    ], validators=[Optional()])
    category = SelectField('培训分类', choices=[
        ('', '-- 请选择 --'),
        ('technical', '技术培训'),
        ('management', '管理培训'),
        ('safety', '安全培训'),
        ('compliance', '合规培训'),
        ('other', '其他')
    ], validators=[Optional()])
    
    start_date = DateField('培训开始日期', validators=[
        DataRequired(message='请选择培训开始日期')
    ], format='%Y-%m-%d')
    end_date = DateField('培训结束日期', validators=[
        DataRequired(message='请选择培训结束日期')
    ], format='%Y-%m-%d')
    registration_deadline = DateTimeLocalField('报名截止时间', validators=[
        Optional()
    ], format='%Y-%m-%dT%H:%M')
    
    location = StringField('培训地点', validators=[
        Optional(),
        Length(0, 200, message='地点长度不能超过200个字符')
    ])
    instructor = StringField('培训讲师/机构', validators=[
        Optional(),
        Length(0, 100, message='讲师/机构名称长度不能超过100个字符')
    ])
    
    max_participants = IntegerField('人数上限', validators=[
        Optional(),
        NumberRange(min=0, message='人数上限不能为负数')
    ], default=99)
    
    # 审批人选择（下拉菜单）
    approver_id = SelectField('审批人', coerce=int, validators=[Optional()])
    
    submit = SubmitField('提交')