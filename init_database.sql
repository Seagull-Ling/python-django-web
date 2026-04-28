-- ============================================
-- 工资管理系统数据库初始化脚本
-- 数据库: salary_management
-- ============================================

-- 创建数据库（如果不存在）
-- CREATE DATABASE IF NOT EXISTS salary_management CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- 使用数据库
-- USE salary_management;

-- ============================================
-- 清空表数据（注意：这会删除所有现有数据）
-- ============================================
-- SET FOREIGN_KEY_CHECKS = 0;
-- TRUNCATE TABLE app_salaryhistory;
-- TRUNCATE TABLE app_card;
-- TRUNCATE TABLE app_yewu;
-- TRUNCATE TABLE app_salary;
-- TRUNCATE TABLE app_people;
-- TRUNCATE TABLE app_users;
-- TRUNCATE TABLE app_salary_type;
-- TRUNCATE TABLE app_department;
-- SET FOREIGN_KEY_CHECKS = 1;

-- ============================================
-- 插入部门数据
-- ============================================
INSERT INTO app_department (deptid, deptname, description) VALUES
(1, '技术部', '负责公司技术开发和维护工作'),
(2, '销售部', '负责公司产品销售和客户维护'),
(3, '财务部', '负责公司财务核算和管理'),
(4, '人事部', '负责公司人事招聘和管理'),
(5, '市场部', '负责公司市场推广和品牌建设');

-- ============================================
-- 插入工资类型数据
-- ============================================
INSERT INTO app_salary_type (salary_typeid, typename, hour_pay, plus_pay, base_pay) VALUES
(0, '管理员', 0, 0, 15000),
(1, '正式工', 50, 1000, 8000),
(2, '小时工', 30, 500, 3000),
(3, '提成工', 40, 2000, 5000);

-- ============================================
-- 插入员工数据
-- ============================================
-- 系统管理员
INSERT INTO app_people (peopleid, name, nation, sex, phone, email, address, birthday, date, allsalary, ptype_id, department_id) VALUES
(0, '系统管理员', '汉族', 1, '13800138000', 'admin@company.com', '公司总部', '1980-01-01', '2020-01-01', 15000, 0, 3);

-- 财务人员
INSERT INTO app_people (peopleid, name, nation, sex, phone, email, address, birthday, date, allsalary, ptype_id, department_id) VALUES
(1, '张三', '汉族', 1, '13800138001', 'zhangsan@company.com', '北京市朝阳区', '1990-03-15', '2021-05-10', 8000, 1, 3),
(2, '李四', '汉族', 0, '13800138002', 'lisi@company.com', '北京市海淀区', '1992-07-22', '2022-02-15', 7500, 1, 3);

-- 部门经理
INSERT INTO app_people (peopleid, name, nation, sex, phone, email, address, birthday, date, allsalary, ptype_id, department_id) VALUES
(3, '王五', '汉族', 1, '13800138003', 'wangwu@company.com', '北京市西城区', '1985-11-08', '2019-08-20', 12000, 1, 1),
(4, '赵六', '汉族', 0, '13800138004', 'zhaoliu@company.com', '北京市东城区', '1988-05-12', '2020-03-15', 11000, 1, 2);

-- 普通员工（技术部）
INSERT INTO app_people (peopleid, name, nation, sex, phone, email, address, birthday, date, allsalary, ptype_id, department_id) VALUES
(5, '陈七', '汉族', 1, '13800138005', 'chenqi@company.com', '北京市丰台区', '1995-09-20', '2023-01-10', 6000, 1, 1),
(6, '周八', '汉族', 0, '13800138006', 'zhouba@company.com', '北京市石景山区', '1996-12-05', '2023-03-20', 5500, 1, 1),
(7, '吴九', '汉族', 1, '13800138007', 'wujiu@company.com', '北京市通州区', '1997-04-18', '2023-06-15', 3000, 2, 1);

-- 普通员工（销售部 - 提成工）
INSERT INTO app_people (peopleid, name, nation, sex, phone, email, address, birthday, date, allsalary, ptype_id, department_id) VALUES
(8, '郑十', '汉族', 1, '13800138008', 'zhengshi@company.com', '北京市大兴区', '1994-08-25', '2022-09-10', 5000, 3, 2),
(9, '孙一一', '汉族', 0, '13800138009', 'sunyiyi@company.com', '北京市顺义区', '1993-02-14', '2021-11-05', 5000, 3, 2);

-- 普通员工（人事部）
INSERT INTO app_people (peopleid, name, nation, sex, phone, email, address, birthday, date, allsalary, ptype_id, department_id) VALUES
(10, '钱二二', '汉族', 0, '13800138010', 'qianerer@company.com', '北京市昌平区', '1991-06-30', '2020-07-20', 7000, 1, 4);

-- ============================================
-- 插入用户数据（登录账号）
-- ============================================
INSERT INTO app_users (userid, password, role) VALUES
(0, 'admin123', 'admin'),
(1, '123456', 'finance'),
(2, '123456', 'finance'),
(3, '123456', 'manager'),
(4, '123456', 'manager'),
(5, '123456', 'employee'),
(6, '123456', 'employee'),
(7, '123456', 'employee'),
(8, '123456', 'employee'),
(9, '123456', 'employee'),
(10, '123456', 'employee');

-- ============================================
-- 插入工资数据
-- ============================================
INSERT INTO app_salary (salaryid_id, hour, plus, forfeit, sub) VALUES
(0, 0, 0, 0, 15000),
(1, 160, 0, 0, 8000),
(2, 160, 0, 50, 7450),
(3, 160, 2000, 0, 14000),
(4, 160, 1500, 0, 12500),
(5, 160, 0, 0, 6000),
(6, 160, 0, 100, 5400),
(7, 120, 0, 0, 3600),
(8, 160, 4000, 0, 9000),
(9, 160, 6000, 0, 11000),
(10, 160, 0, 0, 7000);

-- ============================================
-- 插入业务数据示例
-- ============================================
INSERT INTO app_yewu (yewuid, yewupeopleid_id, title, person, beizhu, date, money, ispermiss, isover) VALUES
(1, 8, '客户A系统开发', '客户A', '企业管理系统开发项目', '2026-01-15', 50000, 1, 1),
(2, 8, '客户B网站建设', '客户B', '企业官网改版', '2026-02-20', 30000, 1, 1),
(3, 9, '客户C移动APP', '客户C', '移动端应用开发', '2026-03-10', 80000, 0, 1),
(4, 9, '客户D数据服务', '客户D', '数据分析服务', '2026-04-05', 25000, 0, 0),
(5, 8, '客户E云服务', '客户E', '云服务部署', '2026-04-15', 45000, 0, 0);

-- ============================================
-- 插入工资历史数据示例
-- ============================================
INSERT INTO app_salaryhistory (people_id, year, month, base_salary, hour_salary, bonus, forfeit, total_salary, created_at) VALUES
(1, 2026, 1, 8000, 0, 0, 0, 8000, NOW()),
(2, 2026, 1, 7500, 0, 0, 50, 7450, NOW()),
(3, 2026, 1, 12000, 0, 2000, 0, 14000, NOW()),
(8, 2026, 1, 5000, 0, 2000, 0, 7000, NOW()),
(9, 2026, 1, 5000, 0, 3000, 0, 8000, NOW()),
(1, 2026, 2, 8000, 0, 500, 0, 8500, NOW()),
(2, 2026, 2, 7500, 0, 0, 0, 7500, NOW()),
(3, 2026, 2, 12000, 0, 1500, 0, 13500, NOW()),
(8, 2026, 2, 5000, 0, 4000, 0, 9000, NOW()),
(9, 2026, 2, 5000, 0, 6000, 0, 11000, NOW()),
(1, 2026, 3, 8000, 0, 0, 0, 8000, NOW()),
(2, 2026, 3, 7500, 0, 0, 0, 7500, NOW());

-- ============================================
-- 插入打卡记录示例
-- ============================================
INSERT INTO app_card (cardid_id, start, over, date, hours) VALUES
(1, 9, 18, '2026-04-28', 9),
(2, 9, 18, '2026-04-28', 9),
(3, 9, 19, '2026-04-28', 10),
(5, 9, 18, '2026-04-28', 9),
(8, 9, 18, '2026-04-28', 9),
(9, 9, 19, '2026-04-28', 10);

-- ============================================
-- 初始化完成提示
-- ============================================
SELECT '数据库初始化完成！' AS message;
SELECT '默认登录账号：' AS info;
SELECT '工号: 0, 密码: admin123, 角色: 系统管理员' AS admin;
SELECT '工号: 1, 密码: 123456, 角色: 财务人员' AS finance;
SELECT '工号: 3, 密码: 123456, 角色: 部门经理' AS manager;
SELECT '工号: 5, 密码: 123456, 角色: 普通员工' AS employee;
