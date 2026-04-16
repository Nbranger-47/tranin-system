"""审批表单"""
from flask_wtf import FlaskForm
from wtforms import TextAreaField, SelectField, SubmitField
from wtforms.validators import DataRequired, Length


class ApprovalForm(FlaskForm):
    """审批表单"""
    status = SelectField('审批结果', choices=[
        ('approved', '通过'),
        ('rejected', '驳回')
    ], validators=[DataRequired(message='请选择审批结果')])
    comment = TextAreaField('审批意见', validators=[
        Length(0, 500, message='审批意见长度不能超过500个字符')
    ])
    submit = SubmitField('提交审批')