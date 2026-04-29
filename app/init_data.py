# -*- coding: utf-8 -*-
import os
import sys
from datetime import datetime, date

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from app.excel_manager import init_excel_files, write_excel, read_excel, get_next_id

def init_test_data():
    init_excel_files()
    
    salary_types = [
        {'salary_typeid': 0, 'typename': '管理员', 'hour_pay': 0, 'plus_pay': 0, 'base_pay': 8000},
        {'salary_typeid': 1, 'typename': '正式工', 'hour_pay': 50, 'plus_pay': 0, 'base_pay': 5000},
        {'salary_typeid': 2, 'typename': '小时工', 'hour_pay': 30, 'plus_pay': 0, 'base_pay': 0},
        {'salary_typeid': 3, 'typename': '提成工', 'hour_pay': 0, 'plus_pay': 500, 'base_pay': 2000},
    ]
    write_excel('salary_types.xlsx', salary_types, append=False)
    
    departments = [
        {'dept_id': 1, 'dept_name': '技术部'},
        {'dept_id': 2, 'dept_name': '销售部'},
        {'dept_id': 3, 'dept_name': '市场部'},
        {'dept_id': 4, 'dept_name': '财务部'},
        {'dept_id': 5, 'dept_name': '行政部'},
    ]
    write_excel('departments.xlsx', departments, append=False)
    
    users = [
        {'userid': 0, 'password': 'admin'},
        {'userid': 1, 'password': '123456'},
        {'userid': 2, 'password': '123456'},
        {'userid': 3, 'password': '123456'},
        {'userid': 4, 'password': '123456'},
        {'userid': 5, 'password': '123456'},
    ]
    write_excel('users.xlsx', users, append=False)
    
    people = [
        {'peopleid': 0, 'name': '管理员', 'nation': '汉', 'sex': True, 'phone': '13800138000', 'email': 'admin@company.com', 'address': '北京市海淀区', 'birthday': date(1980, 1, 1), 'date': date(2010, 1, 1), 'allsalary': 0, 'ptype_id': 0, 'dept_id': 4},
        {'peopleid': 1, 'name': '张三', 'nation': '汉', 'sex': True, 'phone': '13800138001', 'email': 'zhangsan@company.com', 'address': '北京市朝阳区', 'birthday': date(1990, 5, 15), 'date': date(2018, 3, 1), 'allsalary': 0, 'ptype_id': 1, 'dept_id': 1},
        {'peopleid': 2, 'name': '李四', 'nation': '汉', 'sex': False, 'phone': '13800138002', 'email': 'lisi@company.com', 'address': '北京市西城区', 'birthday': date(1992, 8, 20), 'date': date(2019, 6, 15), 'allsalary': 0, 'ptype_id': 1, 'dept_id': 1},
        {'peopleid': 3, 'name': '王五', 'nation': '汉', 'sex': True, 'phone': '13800138003', 'email': 'wangwu@company.com', 'address': '北京市东城区', 'birthday': date(1988, 3, 10), 'date': date(2017, 1, 1), 'allsalary': 0, 'ptype_id': 3, 'dept_id': 2},
        {'peopleid': 4, 'name': '赵六', 'nation': '汉', 'sex': False, 'phone': '13800138004', 'email': 'zhaoliu@company.com', 'address': '北京市丰台区', 'birthday': date(1995, 11, 25), 'date': date(2020, 2, 1), 'allsalary': 0, 'ptype_id': 3, 'dept_id': 2},
        {'peopleid': 5, 'name': '钱七', 'nation': '汉', 'sex': True, 'phone': '13800138005', 'email': 'qianqi@company.com', 'address': '北京市石景山区', 'birthday': date(1993, 7, 7), 'date': date(2019, 9, 1), 'allsalary': 0, 'ptype_id': 2, 'dept_id': 3},
    ]
    write_excel('people.xlsx', people, append=False)
    
    salary = [
        {'salaryid_id': 0, 'hour': 0, 'plus': 0, 'forfeit': 0, 'sub': 0},
        {'salaryid_id': 1, 'hour': 160, 'plus': 0, 'forfeit': 0, 'sub': 5000},
        {'salaryid_id': 2, 'hour': 168, 'plus': 0, 'forfeit': 50, 'sub': 4950},
        {'salaryid_id': 3, 'hour': 0, 'plus': 1500, 'forfeit': 0, 'sub': 3500},
        {'salaryid_id': 4, 'hour': 0, 'plus': 2000, 'forfeit': 0, 'sub': 4000},
        {'salaryid_id': 5, 'hour': 120, 'plus': 0, 'forfeit': 0, 'sub': 3600},
    ]
    write_excel('salary.xlsx', salary, append=False)
    
    salary_records = []
    record_id = 1
    for year in [2025, 2026]:
        for month in range(1, 13):
            if year == 2026 and month > 4:
                continue
            for peopleid in range(1, 6):
                base_salary = {
                    1: {'base': 5000, 'hour': 160 + month * 2, 'plus': 0, 'forfeit': month * 10},
                    2: {'base': 5000, 'hour': 158 + month * 3, 'plus': 0, 'forfeit': month * 5},
                    3: {'base': 2000, 'hour': 0, 'plus': 1000 + month * 200, 'forfeit': 0},
                    4: {'base': 2000, 'hour': 0, 'plus': 1200 + month * 150, 'forfeit': 0},
                    5: {'base': 0, 'hour': 100 + month * 10, 'plus': 0, 'forfeit': 0},
                }
                s = base_salary.get(peopleid, {'base': 0, 'hour': 0, 'plus': 0, 'forfeit': 0})
                total = s['base'] + s['hour'] * (30 if peopleid == 5 else 0) + s['plus'] - s['forfeit']
                salary_records.append({
                    'id': record_id,
                    'peopleid': peopleid,
                    'year': year,
                    'month': month,
                    'hour': s['hour'],
                    'plus': s['plus'],
                    'forfeit': s['forfeit'],
                    'base_pay': s['base'],
                    'total_salary': total,
                    'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                })
                record_id += 1
    write_excel('salary_records.xlsx', salary_records, append=False)
    
    yewu = []
    yewu_id = 1
    for year in [2025, 2026]:
        for month in range(1, 13):
            if year == 2026 and month > 4:
                continue
            for peopleid in [3, 4]:
                yewu.append({
                    'yewuid': yewu_id,
                    'yewupeopleid_id': peopleid,
                    'title': f'{year}年{month}月项目-{yewu_id}',
                    'person': '客户' + str(yewu_id),
                    'beizhu': '业务备注' + str(yewu_id),
                    'date': date(year, month, 15),
                    'money': 5000 + month * 1000 + yewu_id * 500,
                    'ispermiss': True,
                    'isover': True
                })
                yewu_id += 1
    write_excel('yewu.xlsx', yewu, append=False)
    
    print("测试数据初始化完成！")
    print("\n测试账号：")
    print("  管理员: userid=0, password=admin")
    print("  员工: userid=1-5, password=123456")

if __name__ == '__main__':
    init_test_data()
