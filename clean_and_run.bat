@echo off
echo ============================================
echo 清理 Python 缓存并重新启动 Django
echo ============================================
echo.

echo [1/3] 删除所有 Python 缓存文件...
cd /d d:\TREA\python-django-web

REM 删除所有 .pyc 文件
for /r %%f in (*.pyc) do (
    echo Deleting: %%f
    del "%%f"
)

REM 删除所有 __pycache__ 目录
for /d /r %%d in (__pycache__) do (
    echo Deleting: %%d
    rmdir /s /q "%%d"
)

echo.
echo [2/3] 激活 conda 环境 test1...
call conda activate test1

echo.
echo [3/3] 启动 Django 开发服务器...
echo.
echo 请确保:
echo   1. 数据库迁移已完成
echo   2. 初始化数据已导入
echo.
echo 访问地址: http://127.0.0.1:8000/
echo.

python manage.py runserver

pause
