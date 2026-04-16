"""
培训管理系统启动文件
使用 Waitress 生产级 WSGI 服务器（支持多线程）
"""

from app import create_app

app = create_app()

if __name__ == '__main__':
    try:
        from waitress import serve
        print("=" * 50)
        print("培训管理系统 - 生产环境启动")
        print("=" * 50)
        print("服务器：Waitress WSGI Server（多线程）")
        print("地址：http://0.0.0.0:5010")
        print("局域网访问：http://[本机 IP]:5010")
        print("=" * 50)
        # 启动 Waitress 服务器，支持多线程并发
        serve(app, host='0.0.0.0', port=5010, threads=10, connection_limit=100)
    except ImportError:
        print("未安装 waitress，使用 Flask 开发服务器...")
        print("建议安装：pip install waitress")
        app.run(host='0.0.0.0', port=5010, debug=True, threaded=True)