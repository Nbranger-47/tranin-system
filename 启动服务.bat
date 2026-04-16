@echo off
chcp 65001 >nul
title 培训管理系统

echo ================================================
echo          培训管理系统 - 一键启动
echo ================================================
echo.

REM 检查 Python 是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到 Python，请先安装 Python
    pause
    exit /b 1
)

echo [1/3] 检查并安装 waitress 服务器...
pip install waitress -i https://pypi.tuna.tsinghua.edu.cn/simple --quiet

echo [2/3] 启动 Waitress 生产级服务器...
echo [3/3] 服务地址：http://0.0.0.0:5010
echo.
echo ================================================
echo  按 Ctrl+C 可停止服务
echo ================================================
echo.

REM 启动服务
python run.py

pause