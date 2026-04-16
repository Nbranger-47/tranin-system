"""应用工厂"""
from flask import Flask
from flask_bootstrap import Bootstrap5
from config import config


def create_app(config_name='default'):
    """创建 Flask 应用实例"""
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # 初始化扩展
    from app.extensions import db, login_manager, csrf, migrate
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    migrate.init_app(app, db)
    
    # 初始化 Bootstrap-Flask（提供本地 Bootstrap 资源）
    bootstrap = Bootstrap5(app)
    
    # 注册蓝图
    from app.views.auth import auth as auth_blueprint
    from app.views.main import main as main_blueprint
    from app.views.training import training as training_blueprint
    from app.views.enrollment import enrollment as enrollment_blueprint
    from app.views.approval import approval as approval_blueprint
    from app.views.admin import admin as admin_blueprint
    from app.views.report import report as report_blueprint
    
    app.register_blueprint(auth_blueprint, url_prefix='/auth')
    app.register_blueprint(main_blueprint)
    app.register_blueprint(training_blueprint, url_prefix='/trainings')
    app.register_blueprint(enrollment_blueprint, url_prefix='/enrollments')
    app.register_blueprint(approval_blueprint, url_prefix='/approvals')
    app.register_blueprint(admin_blueprint, url_prefix='/admin')
    app.register_blueprint(report_blueprint, url_prefix='/reports')
    
    # 注册模板过滤器
    register_template_filters(app)
    
    # 注册错误处理
    register_error_handlers(app)
    
    # 创建数据库表
    with app.app_context():
        db.create_all()
        # 创建默认管理员账号
        create_default_admin()
    
    return app


def register_template_filters(app):
    """注册模板过滤器"""
    from datetime import datetime
    
    @app.template_filter('datetime')
    def format_datetime(value, format='%Y-%m-%d %H:%M'):
        """日期时间格式化"""
        if value is None:
            return ""
        return value.strftime(format)
    
    @app.template_filter('date')
    def format_date(value, format='%Y-%m-%d'):
        """日期格式化"""
        if value is None:
            return ""
        return value.strftime(format)
    
    @app.template_filter('status_label')
    def status_label(status):
        """状态标签"""
        status_map = {
            'draft': ('草稿', 'secondary'),
            'pending': ('待审批', 'warning'),
            'approved': ('已批准', 'success'),
            'rejected': ('已驳回', 'danger'),
            'finished': ('已结束', 'info')
        }
        return status_map.get(status, (status, 'secondary'))


def register_error_handlers(app):
    """注册错误处理"""
    from flask import render_template
    
    @app.errorhandler(403)
    def forbidden(e):
        return render_template('errors/403.html'), 403
    
    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('errors/404.html'), 404
    
    @app.errorhandler(500)
    def internal_server_error(e):
        return render_template('errors/500.html'), 500


def create_default_admin():
    """创建默认管理员账号"""
    from app.models.user import User
    from app.extensions import db
    
    # 检查是否已存在管理员
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(
            username='admin',
            name='系统管理员',
            role='admin',
            is_active=True
        )
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()