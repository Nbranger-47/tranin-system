"""报名表单"""
from flask_wtf import FlaskForm
from wtforms import TextAreaField, SubmitField
from wtforms.validators import Optional, Length


class EnrollmentForm(FlaskForm):
    """报名表单"""
    remark = TextAreaField('备注', validators=[
        Optional(),
        Length(0, 500, message='备注长度不能超过500个字符')
    ])
    submit = SubmitField('确认报名')