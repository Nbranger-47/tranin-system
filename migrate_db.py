"""数据库迁移脚本 - 添加approver_id字段"""
import sqlite3
import os

def migrate():
    # 检查数据库文件位置
    possible_paths = [
        'instance/training.db',
        'app.db',
        'training.db'
    ]
    
    db_path = None
    for path in possible_paths:
        if os.path.exists(path):
            db_path = path
            break
    
    if not db_path:
        print("未找到数据库文件，尝试创建新数据库")
        db_path = 'app.db'
    
    print(f"使用数据库: {db_path}")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 检查trainings表是否存在
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='trainings'")
    if not cursor.fetchone():
        print("trainings表不存在，请先运行 init_db.py")
        conn.close()
        return
    
    # 检查当前列
    cursor.execute('PRAGMA table_info(trainings)')
    columns = [col[1] for col in cursor.fetchall()]
    print(f'当前列: {columns}')
    
    # 添加approver_id列如果不存在
    if 'approver_id' not in columns:
        try:
            cursor.execute('ALTER TABLE trainings ADD COLUMN approver_id INTEGER REFERENCES users(id)')
            conn.commit()
            print('已添加 approver_id 列')
        except Exception as e:
            print(f'添加列失败: {e}')
    else:
        print('approver_id 列已存在')
    
    # 验证
    cursor.execute('PRAGMA table_info(trainings)')
    columns = [col[1] for col in cursor.fetchall()]
    print(f'更新后列: {columns}')
    
    conn.close()
    print('数据库迁移完成')

if __name__ == '__main__':
    migrate()