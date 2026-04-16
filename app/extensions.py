"""Flask扩展初始化"""
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from flask_migrate import Migrate

# 初始化扩展
db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()
migrate = Migrate()

# 配置登录管理器
login_manager.login_view = 'auth.login'
login_manager.login_message = '请先登录后再访问此页面'
login_manager.login_message_category = 'warning'


@login_manager.user_loader
def load_user(user_id):
    """加载用户回调函数"""
    from app.models.user import User
    return User.query.get(int(user_id))