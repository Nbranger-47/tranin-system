"""用户表单"""
from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Length, Email, Optional, ValidationError
from app.models.user import User


class UserForm(FlaskForm):
    """用户管理表单"""
    username = StringField('用户名', validators=[
        DataRequired(message='请输入用户名'),
        Length(1, 50, message='用户名长度应在1-50个字符之间')
    ])
    name = StringField('姓名', validators=[
        DataRequired(message='请输入姓名'),
        Length(1, 50, message='姓名长度应在1-50个字符之间')
    ])
    password = PasswordField('密码', validators=[
        Optional(),
        Length(6, 128, message='密码长度至少6个字符')
    ])
    department = SelectField('部门', choices=[], validators=[Optional()])
    position = StringField('职位', validators=[Optional(), Length(0, 100)])
    phone = StringField('手机号', validators=[Optional(), Length(0, 20)])
    email = StringField('邮箱', validators=[Optional(), Email(message='邮箱格式不正确'), Length(0, 100)])
    role = SelectField('角色', choices=[
        ('user', '普通用户'),
        ('leader', '领导'),
        ('admin', '管理员')
    ], validators=[DataRequired(message='请选择角色')])
    is_active = SelectField('状态', choices=[
        ('True', '启用'),
        ('False', '禁用')
    ], validators=[DataRequired(message='请选择状态')])
    submit = SubmitField('保存')
    
    def __init__(self, original_username=None, *args, **kwargs):
        super(UserForm, self).__init__(*args, **kwargs)
        self.original_username = original_username
    
    def validate_username(self, field):
        """验证用户名是否已存在"""
        if field.data != self.original_username:
            if User.query.filter_by(username=field.data).first():
                raise ValidationError('该用户名已被使用')


class UserProfileForm(FlaskForm):
    """用户个人资料表单"""
    name = StringField('姓名', validators=[
        DataRequired(message='请输入姓名'),
        Length(1, 50, message='姓名长度应在1-50个字符之间')
    ])
    department = StringField('部门', validators=[Optional(), Length(0, 100)])
    position = StringField('职位', validators=[Optional(), Length(0, 100)])
    phone = StringField('手机号', validators=[Optional(), Length(0, 20)])
    email = StringField('邮箱', validators=[Optional(), Email(message='邮箱格式不正确'), Length(0, 100)])
    submit = SubmitField('保存')