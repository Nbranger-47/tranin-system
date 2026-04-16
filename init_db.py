"""
数据库初始化脚本
创建数据库表并添加初始数据
"""

from app import create_app
from app.extensions import db
from app.models import User, Training, Enrollment, Approval, Department
from werkzeug.security import generate_password_hash
from datetime import date, timedelta

def init_database():
    """初始化数据库"""
    app = create_app()
    
    with app.app_context():
        # 创建所有表
        print("正在创建数据库表...")
        db.create_all()
        
        # 检查是否已有用户
        if User.query.count() == 0:
            print("正在创建初始用户...")
            
            # 创建管理员
            admin = User(
                username='admin',
                name='系统管理员',
                password_hash=generate_password_hash('admin123'),
                role='admin',
                is_active=True
            )
            db.session.add(admin)
            
            # 创建领导用户
            leader = User(
                username='leader',
                name='张领导',
                password_hash=generate_password_hash('leader123'),
                role='leader',
                department='管理层',
                position='部门经理',
                is_active=True
            )
            db.session.add(leader)
            
            # 创建普通用户
            user1 = User(
                username='user1',
                name='李员工',
                password_hash=generate_password_hash('user123'),
                role='user',
                department='技术部',
                position='工程师',
                phone='13800138001',
                email='user1@example.com',
                is_active=True
            )
            db.session.add(user1)
            
            user2 = User(
                username='user2',
                name='王员工',
                password_hash=generate_password_hash('user123'),
                role='user',
                department='市场部',
                position='市场专员',
                phone='13800138002',
                email='user2@example.com',
                is_active=True
            )
            db.session.add(user2)
            
            user3 = User(
                username='user3',
                name='赵员工',
                password_hash=generate_password_hash('user123'),
                role='user',
                department='技术部',
                position='高级工程师',
                phone='13800138003',
                email='user3@example.com',
                is_active=True
            )
            db.session.add(user3)
            
            db.session.commit()
            print("初始用户创建完成！")
            
            # 创建示例培训
            print("正在创建示例培训...")
            
            training1 = Training(
                title='Python编程基础培训',
                type='internal',
                category='技术培训',
                description='本课程将介绍Python编程语言的基础知识，包括数据类型、控制结构、函数、类等核心概念。',
                start_date=date.today() + timedelta(days=7),
                end_date=date.today() + timedelta(days=9),
                location='公司会议室A',
                instructor='技术部',
                max_participants=20,
                applicant_id=user1.id,
                status='approved'
            )
            db.session.add(training1)
            
            training2 = Training(
                title='项目管理实战培训',
                type='external',
                category='管理培训',
                description='邀请外部专家讲解项目管理的方法论和实践经验，包括项目规划、执行、监控和收尾等环节。',
                start_date=date.today() + timedelta(days=14),
                end_date=date.today() + timedelta(days=15),
                location='外部培训中心',
                instructor='外部培训机构',
                max_participants=30,
                applicant_id=user2.id,
                status='approved'
            )
            db.session.add(training2)
            
            training3 = Training(
                title='新员工入职培训',
                type='internal',
                category='入职培训',
                description='面向新入职员工的培训，介绍公司文化、规章制度、工作流程等内容。',
                start_date=date.today() + timedelta(days=3),
                end_date=date.today() + timedelta(days=3),
                location='公司会议室B',
                instructor='人力资源部',
                max_participants=50,
                applicant_id=admin.id,
                status='approved'
            )
            db.session.add(training3)
            
            training4 = Training(
                title='销售技巧提升培训',
                type='internal',
                category='业务培训',
                description='针对销售人员的技能提升培训，包括客户沟通技巧、谈判策略、销售心理学等内容。',
                start_date=date.today() + timedelta(days=21),
                end_date=date.today() + timedelta(days=22),
                location='公司会议室A',
                instructor='市场部经理',
                max_participants=25,
                applicant_id=user2.id,
                status='pending'
            )
            db.session.add(training4)
            
            db.session.commit()
            print("示例培训创建完成！")
            
            # 创建示例报名
            print("正在创建示例报名...")
            
            enrollment1 = Enrollment(
                training_id=training1.id,
                user_id=user1.id,
                status='enrolled'
            )
            db.session.add(enrollment1)
            
            enrollment2 = Enrollment(
                training_id=training1.id,
                user_id=user2.id,
                status='enrolled'
            )
            db.session.add(enrollment2)
            
            enrollment3 = Enrollment(
                training_id=training2.id,
                user_id=user1.id,
                status='enrolled'
            )
            db.session.add(enrollment3)
            
            enrollment4 = Enrollment(
                training_id=training3.id,
                user_id=user1.id,
                status='enrolled'
            )
            db.session.add(enrollment4)
            
            enrollment5 = Enrollment(
                training_id=training3.id,
                user_id=user2.id,
                status='enrolled'
            )
            db.session.add(enrollment5)
            
            enrollment6 = Enrollment(
                training_id=training3.id,
                user_id=user3.id,
                status='enrolled'
            )
            db.session.add(enrollment6)
            
            db.session.commit()
            print("示例报名创建完成！")
            
            # 创建示例审批记录
            print("正在创建示例审批记录...")
            
            approval1 = Approval(
                training_id=training1.id,
                approver_id=leader.id,
                status='approved',
                comment='同意开展培训'
            )
            db.session.add(approval1)
            
            approval2 = Approval(
                training_id=training2.id,
                approver_id=leader.id,
                status='approved',
                comment='培训内容很有价值，同意'
            )
            db.session.add(approval2)
            
            approval3 = Approval(
                training_id=training3.id,
                approver_id=leader.id,
                status='approved',
                comment='同意'
            )
            db.session.add(approval3)
            
            db.session.commit()
            print("示例审批记录创建完成！")
            
        else:
            print("数据库已有数据，跳过初始化。")
        
        print("\n数据库初始化完成！")
        print("\n默认账户信息：")
        print("-" * 40)
        print("管理员账户：admin / admin123")
        print("领导账户：leader / leader123")
        print("普通用户：user1 / user123")
        print("普通用户：user2 / user123")
        print("普通用户：user3 / user123")
        print("-" * 40)

if __name__ == '__main__':
    init_database()