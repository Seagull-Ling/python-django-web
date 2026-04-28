@echo off
echo ============================================
echo 工资管理系统 - 快速启动脚本
echo ============================================
echo.

echo [1/4] 激活 conda 环境 test1...
call conda activate test1

echo.
echo [2/4] 运行数据库迁移...
python manage.py makemigrations
python manage.py migrate

echo.
echo [3/4] 请手动导入初始化数据:
echo    mysql -u root -p88888888 salary_management ^< init_database.sql
echo.
echo 或者在 MySQL 中执行:
echo    source d:/TREA/python-django-web/init_database.sql
echo.

pause

echo.
echo [4/4] 启动 Django 开发服务器...
python manage.py runserver

echo.
echo 服务器已启动!
echo 访问地址: http://127.0.0.1:8000/
echo.
echo 测试账号:
echo   系统管理员: 工号 0, 密码 admin123
echo   财务人员:   工号 1, 密码 123456
echo   部门经理:   工号 3, 密码 123456
echo   普通员工:   工号 5, 密码 123456
echo.
pause
