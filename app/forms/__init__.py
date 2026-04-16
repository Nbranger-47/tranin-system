"""表单验证"""
from app.forms.auth import LoginForm, RegistrationForm, ChangePasswordForm
from app.forms.training import TrainingForm
from app.forms.enrollment import EnrollmentForm
from app.forms.approval import ApprovalForm
from app.forms.user import UserForm, UserProfileForm

__all__ = [
    'LoginForm', 'RegistrationForm', 'ChangePasswordForm',
    'TrainingForm', 'EnrollmentForm', 'ApprovalForm',
    'UserForm', 'UserProfileForm'
]