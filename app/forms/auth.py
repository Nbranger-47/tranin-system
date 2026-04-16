"""认证表单"""
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError
from app.models.user import User


class LoginForm(FlaskForm):
    """登录表单"""
    username = StringField('用户名', validators=[
        DataRequired(message='请输入用户名'),
        Length(1, 50, message='用户名长度应在1-50个字符之间')
    ])
    password = PasswordField('密码', validators=[
        DataRequired(message='请输入密码')
    ])
    remember_me = BooleanField('记住我')
    submit = SubmitField('登录')


class RegistrationForm(FlaskForm):
    """注册表单（管理员创建用户时使用）"""
    username = StringField('用户名', validators=[
        DataRequired(message='请输入用户名'),
        Length(1, 50, message='用户名长度应在1-50个字符之间')
    ])
    name = StringField('姓名', validators=[
        DataRequired(message='请输入姓名'),
        Length(1, 50, message='姓名长度应在1-50个字符之间')
    ])
    password = PasswordField('密码', validators=[
        DataRequired(message='请输入密码'),
        Length(6, 128, message='密码长度至少6个字符')
    ])
    password2 = PasswordField('确认密码', validators=[
        DataRequired(message='请确认密码'),
        EqualTo('password', message='两次输入的密码不一致')
    ])
    department = StringField('部门', validators=[Length(0, 100)])
    position = StringField('职位', validators=[Length(0, 100)])
    phone = StringField('手机号', validators=[Length(0, 20)])
    email = StringField('邮箱', validators=[Email(message='邮箱格式不正确'), Length(0, 100)])
    role = StringField('角色', validators=[DataRequired(message='请选择角色')])
    submit = SubmitField('创建用户')
    
    def validate_username(self, field):
        """验证用户名是否已存在"""
        if User.query.filter_by(username=field.data).first():
            raise ValidationError('该用户名已被使用')


class ChangePasswordForm(FlaskForm):
    """修改密码表单"""
    old_password = PasswordField('原密码', validators=[
        DataRequired(message='请输入原密码')
    ])
    new_password = PasswordField('新密码', validators=[
        DataRequired(message='请输入新密码'),
        Length(6, 128, message='密码长度至少6个字符')
    ])
    new_password2 = PasswordField('确认新密码', validators=[
        DataRequired(message='请确认新密码'),
        EqualTo('new_password', message='两次输入的密码不一致')
    ])
    submit = SubmitField('修改密码')